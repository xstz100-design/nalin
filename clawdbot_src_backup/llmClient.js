/**
 * Nalin MAS LLM 客户端 - 增强版 (集成本地大模型)
 * 适配 AWorld Nalin Multi-Agent System API v2.1
 * 
 * 新特性（2026-01-31更新）：
 * - ✅ 自动会话管理：无需手动创建会话
 * - ✅ 简化API调用：只需 user_id + message
 * - ✅ 会话自动复用：相同user_id自动使用同一会话
 * - ✨ 本地大模型支持：集成 Ollama 本地模型
 * - ✨ 混合模式：本地模型 + 云端模型智能组合
 * - ✨ 自动回退：本地模型不可用自动使用原始系统
 * 
 * API端点：
 * - POST /chat - 发送消息（自动管理会话，支持模型选择）
 * - GET /health - 健康检查
 * - GET /models - 可用模型列表
 */

const axios = require('axios');

class NalinLLMClient {
    constructor(apiUrl, timeout = 60000, modelMode = 'local') {  // 增加超时到60秒（等待AI生成）
        this.apiUrl = apiUrl || process.env.LLM_API_URL || 'http://host.docker.internal:8002';
        this.timeout = timeout;
        this.modelMode = modelMode || process.env.MODEL_MODE || 'local';  // local | hybrid
        this.stats = {
            totalRequests: 0,
            successfulRequests: 0,
            failedRequests: 0,
            modelMode: this.modelMode
        };

        console.log(`🤖 [Nalin MAS Client v2.1] API: ${this.apiUrl}`);
        console.log(`⚙️  [配置] 超时设置: ${timeout}ms`);
        console.log(`🌐 [模型] 模式: ${this.modelMode}`);
    }

    /**
     * 查询Nalin MAS（增强版 - 自动会话管理 + 本地模型支持 + 重试机制）
     * 
     * @param {string} phone - WhatsApp电话号码（作为user_id）
     * @param {string} message - 用户消息
     * @param {string} userName - 用户名（可选）
     * @param {object} metadata - 额外元数据（可选）
     * @param {string} modelMode - 模型模式: 'local' | 'hybrid'（可选）
     * @returns {Promise<string>} Nalin的回复
     */
    async query(phone, message, userName = null, metadata = {}, modelMode = null) {
        const maxRetries = 2;
        const retryDelays = [2000, 5000]; // 2秒、5秒重试延迟
        
        for (let attempt = 0; attempt <= maxRetries; attempt++) {
            try {
                return await this.queryInternal(phone, message, userName, metadata, modelMode, attempt, maxRetries);
            } catch (error) {
                // 判断是否应该重试
                const shouldRetry = this.shouldRetry(error) && attempt < maxRetries;
                
                if (shouldRetry) {
                    const delayMs = retryDelays[attempt];
                    console.log(`🔄 [Nalin重试] 第${attempt + 1}次重试，等待${delayMs / 1000}秒...`);
                    await this.sleep(delayMs);
                    continue;
                } else {
                    // 不重试或已达最大重试次数
                    this.stats.failedRequests++;
                    return this.handleError(error, phone);
                }
            }
        }
    }

    /**
     * 内部查询方法（单次请求）
     */
    async queryInternal(phone, message, userName, metadata, modelMode, attempt, maxRetries) {
        this.stats.totalRequests++;
        
        const attemptStr = attempt > 0 ? ` [重试 ${attempt}/${maxRetries}]` : '';
        console.log(`📤 [Nalin${attemptStr}] 发送: ${message.substring(0, 30)}...`);
        console.log(`👤 [用户] ID: ${phone}, 名称: ${userName || '未知'}`);
        
        // 使用增强的API（自动会话管理 + 模型选择）
        const payload = {
            user_id: phone,  // WhatsApp号码作为唯一标识
            message: message,
            user_name: userName || null,  // 传递用户名给Nalin
            model_mode: modelMode || this.modelMode  // local | hybrid
        };

        const response = await axios.post(
            `${this.apiUrl}/chat`,
            payload,
            {
                timeout: this.timeout,
                headers: { 'Content-Type': 'application/json' }
            }
        );

        const reply = response.data.response;
        const sessionId = response.data.session_id;
        const conversationCount = response.data.conversation_count;
        const modelUsed = response.data.metadata?.model_used || 'unknown';
        
        console.log(`📥 [Nalin] 回复: ${reply.substring(0, 50)}...`);
        console.log(`📋 [会话] ID: ${sessionId}, 轮次: ${conversationCount}`);
        console.log(`🤖 [模型] 使用: ${modelUsed}`);
        
        this.stats.successfulRequests++;
        return reply;
    }

    /**
     * 判断是否应该重试
     */
    shouldRetry(error) {
        if (!error) return false;
        
        // 重试网络错误
        if (error.code === 'ECONNREFUSED' || error.code === 'ECONNRESET' || 
            error.code === 'ETIMEDOUT' || error.code === 'EHOSTUNREACH') {
            return true;
        }
        
        // 重试超时错误
        if (error.code === 'ECONNABORTED') {
            return true;
        }
        
        // 重试5xx错误
        if (error.response && error.response.status >= 500) {
            return true;
        }
        
        return false;
    }

    /**
     * 延迟函数
     */
    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    /**
     * 健康检查
     */
    async healthCheck() {
        try {
            console.log('🏥 [Nalin] 健康检查...');
            // 🔥 修复：Nalin API的健康检查端点是根路径 /
            const response = await axios.get(`${this.apiUrl}/`, { timeout: 15000 });
            
            if (response.status === 200) {
                console.log('✅ [Nalin] 健康检查通过');
                console.log(`📊 [状态] 服务: ${response.data.service}`);
                console.log(`📊 [状态] 版本: ${response.data.version}`);
                console.log(`📊 [活跃用户] ${response.data.active_users} 个`);
                return true;
            }
            return false;
            
        } catch (error) {
            console.error('❌ [Nalin] 健康检查失败:', error.message);
            console.error('💡 提示: 确保Nalin API运行在', this.apiUrl);
            return false;
        }
    }

    /**
     * 错误处理
     */
    handleError(error, phone = 'unknown') {
        // 超时错误
        if (error.code === 'ECONNABORTED' || error.code === 'ETIMEDOUT') {
            console.error(`⏱️  [Nalin] 请求超时 (${phone})`);
            return 'Sorry, I\'m taking a bit longer to think. Please try again in a moment. 😊';
        }

        // 连接拒绝
        if (error.code === 'ECONNREFUSED') {
            console.error('❌ [Nalin] 无法连接到Nalin服务');
            console.error('💡 请检查:');
            console.error('   1) Nalin API是否运行:');
            console.error('      Windows: .\\start_nalin_local.ps1');
            console.error('      或: python -m uvicorn aworld.examples.nalin_chatbot.nalin_api_server_enhanced:app --port 8002');
            console.error('   2) Ollama 本地模型是否启动: ollama serve');
            console.error('   3) 端口8002是否开放');
            console.error('   4) Docker网络配置是否正确');
            return 'Sorry, the AI service is temporarily unavailable. Please try again later.';
        }

        // HTTP错误
        if (error.response) {
            const status = error.response.status;
            const detail = error.response.data?.detail || error.response.data;
            
            console.error(`❌ [Nalin] API错误 (${status}):`, detail);
            
            if (status === 404) return 'Session expired. Let\'s start fresh! What can I help you with?';
            if (status === 422) return 'Sorry, I didn\'t quite understand that. Could you rephrase?';
            if (status === 503) return 'Service temporarily unavailable. Please try again in a moment.';
        }

        // 未知错误
        console.error('❌ [Nalin] 未知错误:', error.message);
        console.error('堆栈:', error.stack);
        return 'Oops! Something went wrong. Please try again. 😅';
    }

    /**
     * 获取统计信息
     */
    getStats() {
        return {
            ...this.stats,
            successRate: this.stats.totalRequests > 0 
                ? (this.stats.successfulRequests / this.stats.totalRequests * 100).toFixed(2) + '%'
                : '0%',
            activeModelMode: this.modelMode
        };
    }
    
    /**
     * 设置模型模式
     */
    setModelMode(mode) {
        if (['local', 'hybrid'].includes(mode)) {
            this.modelMode = mode;
            this.stats.modelMode = mode;
            console.log(`🌐 [模型] 切换为: ${mode}`);
        } else {
            console.warn(`⚠️  无效的模型模式: ${mode}，支持: local | hybrid`);
        }
    }
}

module.exports = NalinLLMClient;
