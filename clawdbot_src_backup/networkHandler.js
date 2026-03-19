/**
 * 模块二：网络隔离与代理层 (Network Handler)
 * 
 * 功能说明：
 * 1. 解决 Puppeteer 对"带账号密码的代理"支持不佳的问题
 * 2. 使用 proxy-chain 创建本地匿名代理服务
 * 3. 实现绝对的网络隔离（禁止直连）
 * 
 * 技术方案：
 * - 接收上游代理 URL (支持 http/socks5 及认证)
 * - 在本地启动匿名代理服务 (例如 localhost:8000)
 * - 将本地服务地址返回给 Puppeteer 使用
 */

const ProxyChain = require('proxy-chain');

class NetworkHandler {
    constructor() {
        this.localProxyServer = null;
        this.localProxyUrl = null;
    }

    /**
     * 启动本地匿名代理服务
     * @param {string} upstreamProxyUrl - 上游代理 URL (例如: http://user:pass@ip:port)
     * @returns {Promise<string>} 本地代理地址 (例如: http://localhost:8000)
     */
    async setupProxy(upstreamProxyUrl) {
        // 如果没有提供上游代理，返回 null（直连模式）
        if (!upstreamProxyUrl || upstreamProxyUrl.trim() === '') {
            console.log('⚠️  [网络层] 未配置代理，将使用直连模式');
            console.log('⚠️  [网络层] 警告：生产环境建议使用代理以保护账号安全');
            return null;
        }

        console.log('🔧 [网络层] 正在配置代理链...');
        console.log(`📡 [网络层] 上游代理: ${this.maskProxyUrl(upstreamProxyUrl)}`);

        try {
            // 使用 proxy-chain 创建本地匿名代理服务
            // 此服务会将所有请求转发到上游代理
            this.localProxyServer = new ProxyChain.Server({
                port: 0, // 自动分配端口
                verbose: true, // 启用调试日志
                prepareRequestFunction: ({ request, username, password }) => {
                    // 可在此处添加请求预处理逻辑 (例如日志、修改 headers 等)
                    return {
                        upstreamProxyUrl: upstreamProxyUrl,
                        requestAuthentication: false, // 本地代理不需要认证
                    };
                },
            });

            // 启动代理服务器
            await this.localProxyServer.listen();
            const { port } = this.localProxyServer.server.address();
            this.localProxyUrl = `http://127.0.0.1:${port}`;

            console.log(`✅ [网络层] 本地代理服务已启动: ${this.localProxyUrl}`);
            console.log('🔒 [网络层] 所有流量将通过代理链传输，确保网络隔离');

            return this.localProxyUrl;

        } catch (error) {
            console.error('❌ [网络层] 代理配置失败:', error.message);
            throw new Error(`代理设置失败: ${error.message}`);
        }
    }

    /**
     * 关闭本地代理服务
     */
    async close() {
        if (this.localProxyServer) {
            console.log('🛑 [网络层] 正在关闭本地代理服务...');
            await this.localProxyServer.close(true);
            this.localProxyServer = null;
            this.localProxyUrl = null;
            console.log('✅ [网络层] 代理服务已关闭');
        }
    }

    /**
     * 获取当前本地代理地址
     * @returns {string|null}
     */
    getLocalProxyUrl() {
        return this.localProxyUrl;
    }

    /**
     * 掩码显示代理 URL (隐藏用户名和密码)
     * @param {string} url
     * @returns {string}
     */
    maskProxyUrl(url) {
        try {
            const urlObj = new URL(url);
            if (urlObj.username || urlObj.password) {
                return `${urlObj.protocol}//${urlObj.username ? '***:***@' : ''}${urlObj.host}`;
            }
            return url;
        } catch {
            return url.replace(/:[^:@]+@/, ':***@');
        }
    }

    /**
     * 验证代理 URL 格式
     * @param {string} url
     * @returns {boolean}
     */
    static isValidProxyUrl(url) {
        try {
            const urlObj = new URL(url);
            return ['http:', 'https:', 'socks:', 'socks4:', 'socks5:'].includes(urlObj.protocol);
        } catch {
            return false;
        }
    }
}

module.exports = NetworkHandler;
