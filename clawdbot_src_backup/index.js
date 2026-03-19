/**
 * 模块四：Bot 核心逻辑 (Main Application)
 * 
 * 功能说明：
 * 1. 整合 WhatsApp 客户端、代理和 LLM
 * 2. 实现消息监听和自动回复
 * 3. Session 持久化和反风控机制
 * 
 * 技术方案：
 * - whatsapp-web.js + Puppeteer
 * - LocalAuth 持久化
 * - 代理链 + LLM 智能回复
 */

const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const NetworkHandler = require('./networkHandler');
const LLMClient = require('./llmClient');
const MessageQueue = require('./messageQueue');

class ClawbotMatrix {
    constructor() {
        // 从环境变量读取配置
        this.sessionId = process.env.SESSION_ID || 'default';
        this.upstreamProxy = process.env.UPSTREAM_PROXY_URL;
        // ✅ 修复：添加默认值（本地开发）
        this.llmApiUrl = process.env.LLM_API_URL || 'http://localhost:8002';

        // 初始化组件
        this.networkHandler = new NetworkHandler();
        this.llmClient = null;
        this.whatsappClient = null;
        this.isReady = false;
        
        // ✅ 添加：消息队列（处理发送失败）
        this.messageQueue = new MessageQueue('./queue');
        
        // ✅ 添加：消息速率限制（防风控）
        this.userRateLimit = new Map();
        this.rateLimitMs = 2000;  // 最少 2 秒间隔

        console.log('\n' + '='.repeat(60));
        console.log('🤖 Clawbot Matrix - WhatsApp 智能客服系统');
        console.log('='.repeat(60));
        console.log(`📱 会话 ID: ${this.sessionId}`);
        console.log(`🌐 LLM API: ${this.llmApiUrl}`);
        console.log('='.repeat(60) + '\n');
    }

    /**
     * 初始化系统
     */
    async initialize() {
        try {
            // 反风控：随机延迟启动 (1-10 秒)
            const delay = Math.floor(Math.random() * 9000) + 1000;
            console.log(`⏰ [启动] 随机延迟 ${delay / 1000} 秒以避免批量检测...`);
            await this.sleep(delay);

            // 1. 配置网络代理（可选）
            let localProxyUrl = null;
            if (this.upstreamProxy) {
                console.log('\n📡 [第 1 步] 配置网络代理层...');
                localProxyUrl = await this.networkHandler.setupProxy(this.upstreamProxy);
            } else {
                console.log('\n📡 [第 1 步] 跳过代理配置（直连模式）...');
            }

            // 2. 初始化 LLM 客户端（增强版 - 支持本地模型）
            console.log('\n🤖 [第 2 步] 连接本地大模型...');
            const modelMode = process.env.MODEL_MODE || 'local';  // local | hybrid
            this.llmClient = new LLMClient(this.llmApiUrl, 60000, modelMode);
            
            console.log(`   ✨ 模型模式: ${modelMode}`);
            console.log(`   📍 Nalin API: ${this.llmApiUrl || 'http://host.docker.internal:8002'}`);
            
            // 执行健康检查
            const isLLMHealthy = await this.llmClient.healthCheck();
            if (!isLLMHealthy) {
                console.warn('⚠️  [警告] LLM 健康检查失败，将使用降级响应');
            }

            // 3. 配置 WhatsApp 客户端
            console.log('\n💬 [第 3 步] 配置 WhatsApp 客户端...');
            await this.setupWhatsAppClient(localProxyUrl);

            // 4. 启动 WhatsApp 客户端
            console.log('\n🚀 [第 4 步] 启动 WhatsApp 客户端...');
            await this.whatsappClient.initialize();

            // 5. 启动消息队列处理
            console.log('\n📤 [第 5 步] 启动消息队列处理...');
            this.setupMessageQueue();

        } catch (error) {
            console.error('❌ [启动失败]', error.message);
            await this.shutdown();
            process.exit(1);
        }
    }

    /**
     * 配置 WhatsApp 客户端
     * @param {string} proxyUrl - 本地代理地址
     */
    async setupWhatsAppClient(proxyUrl) {
        this.whatsappClient = new Client({
            authStrategy: new LocalAuth({
                clientId: this.sessionId,
                dataPath: '/app/sessions',
            }),
            puppeteer: {
                executablePath: process.env.PUPPETEER_EXECUTABLE_PATH || '/usr/bin/chromium',
                args: [
                    // 代理配置（仅当有代理时使用）
                    ...(proxyUrl ? [
                        `--proxy-server=${proxyUrl}`,
                        '--proxy-bypass-list=<-loopback>,nalin_service',
                    ] : []),
                    
                    // Docker 环境必须配置
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    
                    // 性能优化
                    '--disable-dev-shm-usage',
                    '--disable-accelerated-2d-canvas',
                    '--no-first-run',
                    '--no-zygote',
                    '--disable-gpu',
                    
                    // 反风控：标准桌面浏览器 User-Agent
                    '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                ],
                headless: true,
            },
        });

        // 注册事件监听器
        this.registerEventHandlers();
    }

    /**
     * 注册 WhatsApp 事件监听器
     */
    registerEventHandlers() {
        // 1. 二维码生成事件
        this.whatsappClient.on('qr', (qr) => {
            console.log('\n📱 [二维码] 请使用 WhatsApp 扫描以下二维码登录:\n');
            qrcode.generate(qr, { small: true });
            console.log('\n💡 提示: 二维码有效期约 60 秒\n');
        });

        // 2. 认证成功事件
        this.whatsappClient.on('authenticated', async () => {
            console.log('✅ [认证] 认证成功！Session 已保存');
            
            // 认证成功后等待一段时间让客户端完全初始化
            await this.sleep(3000);
            
            // 手动触发就绪逻辑
            try {
                this.isReady = true;
                const info = this.whatsappClient.info;
                if (info) {
                    console.log('\n' + '='.repeat(60));
                    console.log('✅ WhatsApp 客户端已就绪！');
                    console.log('='.repeat(60));
                    console.log(`📱 账号: ${info.pushname || '未知'}`);
                    console.log(`📞 号码: ${info.wid?.user || '未知'}`);
                    console.log(`🔋 电池: ${info.battery || 'N/A'}%`);
                    console.log('='.repeat(60) + '\n');
                    console.log('🎧 开始监听消息...\n');
                }
            } catch (error) {
                console.error('⚠️  [警告] 获取客户端信息失败:', error.message);
            }
        });

        // 3. 客户端就绪事件
        this.whatsappClient.on('ready', async () => {
            this.isReady = true;
            console.log('\n' + '='.repeat(60));
            console.log('✅ WhatsApp 客户端已就绪！');
            console.log('='.repeat(60));
            
            // 获取客户端信息
            const info = this.whatsappClient.info;
            console.log(`📱 账号: ${info.pushname || '未知'}`);
            console.log(`📞 号码: ${info.wid?.user || '未知'}`);
            console.log(`🔋 电池: ${info.battery || 'N/A'}%`);
            console.log('='.repeat(60) + '\n');
            
            console.log('🎧 开始监听消息...\n');
        });

        // 4. 消息接收事件
        this.whatsappClient.on('message', async (message) => {
            console.log(`🔔 [EVENT] message event triggered! From: ${message.from}, Body: ${message.body?.substring(0, 30)}`);
            await this.handleMessage(message);
        });

        // 5. 断开连接事件
        this.whatsappClient.on('disconnected', (reason) => {
            console.log(`⚠️  [断开] 连接已断开: ${reason}`);
            this.isReady = false;
        });

        // 6. 认证失败事件
        this.whatsappClient.on('auth_failure', (message) => {
            console.error('❌ [认证失败]', message);
        });

        // 7. 错误事件
        this.whatsappClient.on('error', (error) => {
            console.error('❌ [客户端错误]', error);
        });
    }

    /**
     * 配置消息队列
     */
    setupMessageQueue() {
        // 设置发送回调
        this.messageQueue.setSendCallback(async (msgItem) => {
            try {
                const { chatId, text } = msgItem;
                const chat = await this.whatsappClient.getChatById(chatId);
                
                if (!chat) {
                    console.error(`❌ [发送队列] 无法找到聊天对象: ${chatId}`);
                    return false;
                }

                // 使用原有的发送逻辑
                await chat.sendMessage(text);
                console.log(`✅ [发送队列] 消息已通过队列发送 (chatId: ${chatId})`);
                return true;

            } catch (error) {
                console.error(`❌ [发送队列] 发送失败:`, error.message);
                return false;
            }
        });

        // 监听队列事件
        this.messageQueue.on('enqueued', (msg) => {
            // 消息入队
        });

        this.messageQueue.on('sent', (msg) => {
            console.log(`✅ [队列事件] 消息已发送: ${msg.id}`);
        });

        this.messageQueue.on('failed', (msg) => {
            console.log(`❌ [队列事件] 消息最终失败: ${msg.id}`);
        });

        // 启动定期处理
        this.messageQueue.startProcessing();
        console.log('✅ [消息队列] 已启动');
    }

    /**
     * 处理收到的消息
     * @param {object} message - WhatsApp 消息对象
     */
    async handleMessage(message) {
        let chat = null;
        try {
            console.log(`🔍 [DEBUG] Handling message - fromMe: ${message.fromMe}, broadcast: ${message.broadcast}, isStatus: ${message.isStatus}`);
            
            // 过滤系统消息和广播消息
            if (message.broadcast || message.isStatus) {
                console.log(`⏭️  [SKIP] System/broadcast message`);
                return;
            }

            // 过滤自己发送的消息
            if (message.fromMe) {
                console.log(`⏭️  [SKIP] Message from me`);
                return;
            }

            // 提取消息信息
            chat = await message.getChat();
            const contact = await message.getContact();
            const messageBody = message.body?.trim();

            // 忽略空消息
            if (!messageBody || messageBody === '') {
                return;
            }

            // 提取用户信息（用于Nalin会话管理）
            const phone = contact.number;  // WhatsApp电话号码作为user_id
            const userName = contact.pushname || contact.name || `User_${phone.slice(-4)}`;
            
            // ✅ 添加：群组消息过滤 - 只处理私聊或被 @ 提及
            if (chat.isGroup) {
                const isMentioned = message.mentionedIds && message.mentionedIds.length > 0;
                if (!isMentioned) {
                    // 忽略群组消息（除非被@）
                    return;
                }
                console.log(`💬 [群组消息] 被 @ 提及: ${chat.name}`);
            }
            
            // ✅ 添加：速率限制检查（防风控）
            const now = Date.now();
            const lastTime = this.userRateLimit.get(phone) || 0;
            if (now - lastTime < this.rateLimitMs) {
                console.warn(`⚠️  [速率限制] 消息过于频繁 (${phone}), 已丢弃`);
                return;
            }
            this.userRateLimit.set(phone, now);
            
            console.log('\n' + '-'.repeat(60));
            console.log(`📩 [收到消息]`);
            console.log(`👤 发送者: ${userName} (${phone})`);
            console.log(`💬 ${chat.isGroup ? '群组' : '私聊'}: ${chat.isGroup ? chat.name : '直接消息'}`);
            console.log(`📝 内容: ${messageBody}`);
            console.log('-'.repeat(60));

            // 显示"正在输入"状态
            await chat.sendStateTyping();

            // 调用 Nalin MAS 获取回复（带会话管理）
            const reply = await this.llmClient.query(phone, messageBody, userName, {
                isGroup: chat.isGroup,
                groupName: chat.isGroup ? chat.name : null
            });

            // 发送回复 - 使用多重备选方案，最后兜底消息队列
            console.log(`📤 [发送] 正在发送回复...`);
            
            let messageSent = false;
            let sendError = null;

            // 方案 1: 使用 message.reply() - 作为引用回复（推荐）
            try {
                console.log(`   尝试方案 1: message.reply()...`);
                await message.reply(reply);
                messageSent = true;
                console.log(`✅ [已回复 - 方案1]: ${reply.substring(0, 50)}...`);
            } catch (error1) {
                console.warn(`⚠️  方案 1 失败: ${error1.message}`);
                sendError = error1;
                
                // 方案 2: 使用 chat.sendMessage() 直接发送
                try {
                    console.log(`   尝试方案 2: chat.sendMessage()...`);
                    await chat.sendMessage(reply);
                    messageSent = true;
                    console.log(`✅ [已回复 - 方案2]: ${reply.substring(0, 50)}...`);
                } catch (error2) {
                    console.warn(`⚠️  方案 2 失败: ${error2.message}`);
                    
                    // 方案 3: 使用 contact.sendMessage() 直接发送
                    try {
                        console.log(`   尝试方案 3: contact.sendMessage()...`);
                        await contact.sendMessage(reply);
                        messageSent = true;
                        console.log(`✅ [已回复 - 方案3]: ${reply.substring(0, 50)}...`);
                    } catch (error3) {
                        console.warn(`⚠️  方案 3 失败: ${error3.message}`);
                        
                        // 方案 4: 使用客户端直接发送（chat ID）
                        try {
                            console.log(`   尝试方案 4: client.sendMessage()...`);
                            await this.whatsappClient.sendMessage(chat.id._serialized, reply);
                            messageSent = true;
                            console.log(`✅ [已回复 - 方案4]: ${reply.substring(0, 50)}...`);
                        } catch (error4) {
                            console.error(`❌ 方案 4 失败: ${error4.message}`);
                            sendError = error4;
                            
                            // ✅ 新增方案 5: 添加到消息队列（最后的兜底）
                            console.log(`   尝试方案 5: 添加到消息队列进行重试...`);
                            const enqueued = this.messageQueue.enqueue(chat.id._serialized, reply, {
                                phone,
                                userName,
                                timestamp: Date.now(),
                                isGroup: chat.isGroup
                            });
                            
                            if (enqueued) {
                                messageSent = true;
                                console.log(`✅ [已入队]: 消息已添加到队列等待重试`);
                            }
                        }
                    }
                }
            }

            if (!messageSent) {
                throw new Error(`所有发送方法都失败了。最后错误: ${sendError.message}`);
            }
            
            console.log('-'.repeat(60) + '\n');

        } catch (error) {
            console.error('❌ [消息处理失败]', error.message);
            console.error('错误堆栈:', error.stack);
            
            // 尝试发送错误提示
            if (chat) {
                try {
                    // 尝试多个方法发送错误提示
                    try {
                        await message.reply('抱歉，消息处理出现问题，请稍后再试。');
                    } catch {
                        await chat.sendMessage('抱歉，消息处理出现问题，请稍后再试。');
                    }
                } catch (replyError) {
                    console.error('❌ [发送错误回复失败]', replyError.message);
                }
            }
        }
    }

    /**
     * 生成系统提示词
     * @param {object} contact - 联系人对象
     * @param {object} chat - 聊天对象
     * @returns {string}
     */
    getSystemPrompt(contact, chat) {
        const userName = contact.pushname || contact.number || '用户';
        const chatType = chat.isGroup ? `群组"${chat.name}"` : '私聊';
        
        return `你是一个专业的 WhatsApp 客服助手。
当前对话信息：
- 用户名: ${userName}
- 对话类型: ${chatType}

请遵循以下规则：
1. 用简洁、友好、专业的语气回复
2. 回复长度控制在 200 字以内
3. 避免使用表情符号（除非用户先使用）
4. 如果遇到无法回答的问题，诚实告知并引导用户联系人工客服
5. 保持礼貌和耐心，即使用户情绪激动

请根据上下文提供最合适的回复。`;
    }

    /**
     * 优雅关闭
     */
    async shutdown() {
        console.log('\n🛑 正在关闭系统...');

        // ✅ 停止消息队列处理
        if (this.messageQueue) {
            this.messageQueue.stopProcessing();
            console.log('✅ 消息队列已停止');
        }

        if (this.whatsappClient) {
            try {
                await this.whatsappClient.destroy();
                console.log('✅ WhatsApp 客户端已关闭');
            } catch (error) {
                console.error('⚠️  关闭 WhatsApp 客户端时出错:', error.message);
            }
        }

        if (this.networkHandler) {
            try {
                await this.networkHandler.close();
            } catch (error) {
                console.error('⚠️  关闭代理服务时出错:', error.message);
            }
        }

        console.log('👋 系统已关闭\n');
    }

    /**
     * 睡眠工具函数
     * @param {number} ms - 毫秒
     */
    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// ============================================================
// 主程序入口
// ============================================================

async function main() {
    const bot = new ClawbotMatrix();

    // 注册进程信号处理
    process.on('SIGINT', async () => {
        console.log('\n\n⚠️  收到 SIGINT 信号');
        await bot.shutdown();
        process.exit(0);
    });

    process.on('SIGTERM', async () => {
        console.log('\n\n⚠️  收到 SIGTERM 信号');
        await bot.shutdown();
        process.exit(0);
    });

    process.on('uncaughtException', async (error) => {
        console.error('\n❌ 未捕获的异常:', error);
        await bot.shutdown();
        process.exit(1);
    });

    // 启动系统
    await bot.initialize();
}

// 执行主程序
main().catch(async (error) => {
    console.error('\n❌ 主程序异常:', error);
    process.exit(1);
});
