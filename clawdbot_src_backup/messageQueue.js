/**
 * 消息队列模块 (Message Queue)
 * 
 * 功能：
 * 1. 持久化消息到本地文件
 * 2. 支持消息重试（指数退避）
 * 3. 支持回调处理
 * 4. 防止重复发送
 * 
 * 使用示例：
 * const queue = new MessageQueue();
 * queue.setSendCallback(async (msg) => { ... });
 * queue.enqueue(chatId, text, metadata);
 * await queue.processQueue();
 */

const fs = require('fs');
const path = require('path');
const EventEmitter = require('events');

class MessageQueue extends EventEmitter {
    constructor(storagePath = './queue') {
        super();
        
        this.storagePath = storagePath;
        this.queueFile = path.join(storagePath, 'message_queue.json');
        this.failedFile = path.join(storagePath, 'failed_messages.json');
        this.sentFile = path.join(storagePath, 'sent_messages.json');
        
        // 发送回调函数
        this.sendCallback = null;
        
        // 配置
        this.config = {
            maxRetries: 3,
            retryDelayMs: 2000,           // 首次重试延迟
            exponentialBackoffFactor: 2,   // 指数退避因子
            maxRetryDelayMs: 60000,        // 最大重试延迟 (60秒)
            processIntervalMs: 5000,       // 处理队列的间隔
            deduplicationWindowMs: 30000   // 30秒内重复的消息视为重复
        };
        
        // 运行状态
        this.isProcessing = false;
        this.processingInterval = null;
        this.sentMessagesCache = new Map(); // {chatId-msgHash -> timestamp}
        
        // 初始化存储目录
        this.initializeStorage();
    }

    /**
     * 初始化存储目录和文件
     */
    initializeStorage() {
        // 创建目录
        if (!fs.existsSync(this.storagePath)) {
            fs.mkdirSync(this.storagePath, { recursive: true });
            console.log(`📁 [消息队列] 创建存储目录: ${this.storagePath}`);
        }

        // 初始化队列文件
        if (!fs.existsSync(this.queueFile)) {
            fs.writeFileSync(this.queueFile, JSON.stringify([], null, 2));
        }

        // 初始化失败文件
        if (!fs.existsSync(this.failedFile)) {
            fs.writeFileSync(this.failedFile, JSON.stringify([], null, 2));
        }

        // 初始化已发送文件
        if (!fs.existsSync(this.sentFile)) {
            fs.writeFileSync(this.sentFile, JSON.stringify([], null, 2));
        }

        // 加载已发送消息到缓存
        this.loadSentMessagesCache();
    }

    /**
     * 加载已发送消息缓存
     */
    loadSentMessagesCache() {
        try {
            const sent = this.readJsonFile(this.sentFile);
            const now = Date.now();
            const windowMs = this.config.deduplicationWindowMs;

            // 只保留窗口内的消息
            for (const msg of sent) {
                if (now - msg.sentTime < windowMs) {
                    const key = this.getMessageHash(msg.chatId, msg.text);
                    this.sentMessagesCache.set(key, msg.sentTime);
                }
            }

            console.log(`📦 [消息队列] 加载了 ${this.sentMessagesCache.size} 条已发送消息缓存`);
        } catch (error) {
            console.error(`⚠️  [消息队列] 加载已发送消息缓存失败:`, error.message);
        }
    }

    /**
     * 设置发送回调
     */
    setSendCallback(callback) {
        this.sendCallback = callback;
    }

    /**
     * 计算消息哈希值（用于去重）
     */
    getMessageHash(chatId, text) {
        const crypto = require('crypto');
        return crypto.createHash('md5').update(`${chatId}:${text}`).digest('hex');
    }

    /**
     * 添加消息到队列
     */
    enqueue(chatId, text, metadata = {}) {
        try {
            // 去重检查
            const msgHash = this.getMessageHash(chatId, text);
            if (this.sentMessagesCache.has(msgHash)) {
                console.log(`⏭️  [消息队列] 跳过重复消息 (chatId: ${chatId})`);
                return false;
            }

            const message = {
                id: this.generateMessageId(),
                chatId,
                text,
                metadata,
                retries: 0,
                createdTime: Date.now(),
                lastRetryTime: null,
                status: 'pending' // pending | sending | sent | failed
            };

            const queue = this.readJsonFile(this.queueFile);
            queue.push(message);
            this.writeJsonFile(this.queueFile, queue);

            console.log(`📤 [消息队列] 入队 (ID: ${message.id}, chatId: ${chatId})`);
            this.emit('enqueued', message);

            return true;
        } catch (error) {
            console.error(`❌ [消息队列] 入队失败:`, error.message);
            return false;
        }
    }

    /**
     * 处理消息队列
     */
    async processQueue() {
        if (this.isProcessing) {
            return; // 避免并发处理
        }

        this.isProcessing = true;

        try {
            const queue = this.readJsonFile(this.queueFile);

            // 筛选待处理的消息
            const pendingMessages = queue.filter(msg => {
                if (msg.status !== 'pending' && msg.status !== 'sending') {
                    return false;
                }

                // 检查是否需要重试
                if (msg.retries > 0) {
                    const retryDelay = this.calculateRetryDelay(msg.retries);
                    const timeSinceLastRetry = Date.now() - msg.lastRetryTime;
                    if (timeSinceLastRetry < retryDelay) {
                        return false; // 还没到重试时间
                    }
                }

                return true;
            });

            if (pendingMessages.length === 0) {
                this.isProcessing = false;
                return;
            }

            console.log(`⚙️  [消息队列] 处理 ${pendingMessages.length} 条待发送消息...`);

            // 依次处理消息
            for (const message of pendingMessages) {
                await this.sendMessage(message);
            }

        } catch (error) {
            console.error(`❌ [消息队列] 处理失败:`, error.message);
        } finally {
            this.isProcessing = false;
        }
    }

    /**
     * 发送单条消息
     */
    async sendMessage(message) {
        try {
            if (!this.sendCallback) {
                throw new Error('发送回调未设置');
            }

            // 更新状态为发送中
            message.status = 'sending';
            message.lastRetryTime = Date.now();
            message.retries += 1;

            // 调用发送回调
            const result = await this.sendCallback(message);

            if (result === true) {
                // 发送成功
                message.status = 'sent';
                this.recordSentMessage(message);
                console.log(`✅ [消息队列] 发送成功 (ID: ${message.id}, 重试: ${message.retries - 1})`);
                this.emit('sent', message);

            } else if (result === false || result instanceof Error) {
                // 发送失败
                if (message.retries < this.config.maxRetries) {
                    // 还有重试次数
                    message.status = 'pending';
                    console.log(`🔄 [消息队列] 重试 (ID: ${message.id}, 重试次数: ${message.retries}/${this.config.maxRetries})`);
                    this.emit('retry', message);
                } else {
                    // 已达到最大重试次数
                    message.status = 'failed';
                    this.recordFailedMessage(message);
                    console.log(`❌ [消息队列] 发送失败，已达最大重试次数 (ID: ${message.id})`);
                    this.emit('failed', message);
                }
            }

            // 更新队列文件
            const queue = this.readJsonFile(this.queueFile);
            const index = queue.findIndex(m => m.id === message.id);
            if (index >= 0) {
                queue[index] = message;
                this.writeJsonFile(this.queueFile, queue);
            }

        } catch (error) {
            console.error(`❌ [消息队列] 发送异常:`, error.message);
            message.status = 'failed';
            this.recordFailedMessage(message);
            this.emit('failed', message);
        }
    }

    /**
     * 记录已发送的消息
     */
    recordSentMessage(message) {
        try {
            const sent = this.readJsonFile(this.sentFile);
            const hash = this.getMessageHash(message.chatId, message.text);

            sent.push({
                id: message.id,
                chatId: message.chatId,
                text: message.text,
                sentTime: Date.now()
            });

            // 只保留最近的1000条
            if (sent.length > 1000) {
                sent.splice(0, sent.length - 1000);
            }

            this.writeJsonFile(this.sentFile, sent);
            this.sentMessagesCache.set(hash, Date.now());

        } catch (error) {
            console.error(`⚠️  [消息队列] 记录已发送消息失败:`, error.message);
        }
    }

    /**
     * 记录失败的消息
     */
    recordFailedMessage(message) {
        try {
            const failed = this.readJsonFile(this.failedFile);

            failed.push({
                id: message.id,
                chatId: message.chatId,
                text: message.text,
                retries: message.retries,
                lastError: message.lastError || '未知错误',
                failedTime: Date.now()
            });

            // 只保留最近的500条
            if (failed.length > 500) {
                failed.splice(0, failed.length - 500);
            }

            this.writeJsonFile(this.failedFile, failed);

        } catch (error) {
            console.error(`⚠️  [消息队列] 记录失败消息失败:`, error.message);
        }
    }

    /**
     * 启动定期处理
     */
    startProcessing() {
        if (this.processingInterval) {
            return; // 已启动
        }

        console.log(`⏰ [消息队列] 启动定期处理 (间隔: ${this.config.processIntervalMs}ms)`);

        // 立即处理一次
        this.processQueue().catch(console.error);

        // 定期处理
        this.processingInterval = setInterval(() => {
            this.processQueue().catch(console.error);
        }, this.config.processIntervalMs);
    }

    /**
     * 停止定期处理
     */
    stopProcessing() {
        if (this.processingInterval) {
            clearInterval(this.processingInterval);
            this.processingInterval = null;
            console.log(`⏹️  [消息队列] 停止定期处理`);
        }
    }

    /**
     * 计算重试延迟时间（指数退避）
     */
    calculateRetryDelay(retryCount) {
        const baseDelay = this.config.retryDelayMs;
        const factor = Math.pow(this.config.exponentialBackoffFactor, retryCount - 1);
        const delay = baseDelay * factor;
        return Math.min(delay, this.config.maxRetryDelayMs);
    }

    /**
     * 生成消息ID
     */
    generateMessageId() {
        return `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    }

    /**
     * 读取JSON文件
     */
    readJsonFile(filePath) {
        try {
            const data = fs.readFileSync(filePath, 'utf8');
            return JSON.parse(data);
        } catch (error) {
            console.error(`⚠️  [文件读取] ${filePath}:`, error.message);
            return [];
        }
    }

    /**
     * 写入JSON文件
     */
    writeJsonFile(filePath, data) {
        try {
            fs.writeFileSync(filePath, JSON.stringify(data, null, 2));
        } catch (error) {
            console.error(`⚠️  [文件写入] ${filePath}:`, error.message);
        }
    }

    /**
     * 获取队列统计信息
     */
    getStats() {
        try {
            const queue = this.readJsonFile(this.queueFile);
            const failed = this.readJsonFile(this.failedFile);
            const sent = this.readJsonFile(this.sentFile);

            const pending = queue.filter(m => m.status === 'pending').length;
            const sending = queue.filter(m => m.status === 'sending').length;
            const sentFromQueue = queue.filter(m => m.status === 'sent').length;

            return {
                pending,
                sending,
                sent: sentFromQueue,
                failed: failed.length,
                totalSent: sent.length,
                queueSize: queue.length
            };
        } catch (error) {
            return {};
        }
    }

    /**
     * 清空队列
     */
    clear() {
        this.writeJsonFile(this.queueFile, []);
        console.log(`🗑️  [消息队列] 已清空`);
    }
}

module.exports = MessageQueue;
