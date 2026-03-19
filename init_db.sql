-- 初始化 PostgreSQL 数据库脚本
-- 创建必要的表和索引
-- 执行时间: 一次性 (Docker 启动时自动执行)

-- ============================================================================
-- 创建 SCHEMA
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS nalin;
SET search_path TO nalin, public;

-- ============================================================================
-- 表 1: 用户会话 (sessions)
-- ============================================================================

CREATE TABLE IF NOT EXISTS sessions (
    session_id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    metadata JSONB DEFAULT '{}',
    status VARCHAR(50) DEFAULT 'active'  -- active, paused, expired
);

CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at);
CREATE INDEX idx_sessions_status ON sessions(status);

-- ============================================================================
-- 表 2: 用户档案 (user_profiles)
-- ============================================================================

CREATE TABLE IF NOT EXISTS user_profiles (
    user_id VARCHAR(255) PRIMARY KEY,
    phone_number VARCHAR(20),
    name VARCHAR(255),
    language VARCHAR(10) DEFAULT 'zh-CN',
    timezone VARCHAR(50) DEFAULT 'UTC',
    profile_picture_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_validated_at TIMESTAMP,
    validation_status VARCHAR(50) DEFAULT 'valid',  -- valid, invalid, needs_fix
    metadata JSONB DEFAULT '{}',
    preferences JSONB DEFAULT '{}',
    flags JSONB DEFAULT '{}'  -- 用于快速检测可疑行为
);

CREATE INDEX idx_user_profiles_phone ON user_profiles(phone_number);
CREATE INDEX idx_user_profiles_created_at ON user_profiles(created_at);
CREATE INDEX idx_user_profiles_validation_status ON user_profiles(validation_status);

-- ============================================================================
-- 表 3: 消息历史 (messages)
-- ============================================================================

CREATE TABLE IF NOT EXISTS messages (
    message_id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
    user_id VARCHAR(255) NOT NULL,
    role VARCHAR(20),  -- user, assistant, system
    content TEXT,
    message_type VARCHAR(50) DEFAULT 'text',  -- text, image, audio, file
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    token_count INTEGER DEFAULT 0,
    embedding_stored BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_messages_session_id ON messages(session_id);
CREATE INDEX idx_messages_user_id ON messages(user_id);
CREATE INDEX idx_messages_role ON messages(role);
CREATE INDEX idx_messages_created_at ON messages(created_at);

-- 自动清理旧消息 (可选: 365 天后删除)
-- ALTER TABLE messages SET (fillfactor = 70);

-- ============================================================================
-- 表 4: 消息汇总 (message_summaries)
-- 用于历史分页优化
-- ============================================================================

CREATE TABLE IF NOT EXISTS message_summaries (
    summary_id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
    user_id VARCHAR(255) NOT NULL,
    turn_count INTEGER,  -- 本汇总覆盖的轮数
    summary_text TEXT,
    key_points JSONB DEFAULT '[]',  -- 关键点数组
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    start_message_id BIGINT,  -- 本汇总对应的消息范围
    end_message_id BIGINT,
    token_count INTEGER DEFAULT 0
);

CREATE INDEX idx_summaries_session_id ON message_summaries(session_id);
CREATE INDEX idx_summaries_created_at ON message_summaries(created_at);
CREATE INDEX idx_summaries_user_id ON message_summaries(user_id);

-- ============================================================================
-- 表 5: API 请求日志 (api_logs)
-- 用于监控和调试
-- ============================================================================

CREATE TABLE IF NOT EXISTS api_logs (
    log_id BIGSERIAL PRIMARY KEY,
    request_id VARCHAR(255) UNIQUE,
    user_id VARCHAR(255),
    session_id VARCHAR(255),
    endpoint VARCHAR(255),
    method VARCHAR(20),  -- GET, POST, PUT, DELETE
    status_code INTEGER,
    response_time_ms INTEGER,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    instance_id VARCHAR(50),  -- 处理请求的实例 ID
    retry_count INTEGER DEFAULT 0
);

CREATE INDEX idx_api_logs_user_id ON api_logs(user_id);
CREATE INDEX idx_api_logs_created_at ON api_logs(created_at);
CREATE INDEX idx_api_logs_status_code ON api_logs(status_code);
CREATE INDEX idx_api_logs_instance_id ON api_logs(instance_id);

-- 自动清理旧日志 (7 天)
-- DELETE FROM api_logs WHERE created_at < CURRENT_TIMESTAMP - INTERVAL '7 days';

-- ============================================================================
-- 表 6: 会话事件 (session_events)
-- 用于追踪会话生命周期事件
-- ============================================================================

CREATE TABLE IF NOT EXISTS session_events (
    event_id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
    user_id VARCHAR(255) NOT NULL,
    event_type VARCHAR(50),  -- created, resumed, paused, expired, recovered
    event_data JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    instance_id VARCHAR(50)
);

CREATE INDEX idx_session_events_session_id ON session_events(session_id);
CREATE INDEX idx_session_events_user_id ON session_events(user_id);
CREATE INDEX idx_session_events_event_type ON session_events(event_type);
CREATE INDEX idx_session_events_created_at ON session_events(created_at);

-- ============================================================================
-- 表 7: 档案变更历史 (profile_changes)
-- 用于追踪档案修改
-- ============================================================================

CREATE TABLE IF NOT EXISTS profile_changes (
    change_id BIGSERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL REFERENCES user_profiles(user_id) ON DELETE CASCADE,
    field_name VARCHAR(100),
    old_value TEXT,
    new_value TEXT,
    change_reason VARCHAR(255),  -- auto_fix, user_update, validation_fix, etc
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    changed_by VARCHAR(50)  -- system, user, admin
);

CREATE INDEX idx_profile_changes_user_id ON profile_changes(user_id);
CREATE INDEX idx_profile_changes_changed_at ON profile_changes(changed_at);
CREATE INDEX idx_profile_changes_change_reason ON profile_changes(change_reason);

-- ============================================================================
-- 视图 1: 活跃用户统计 (v_active_users)
-- ============================================================================

CREATE OR REPLACE VIEW v_active_users AS
SELECT 
    COUNT(DISTINCT user_id) as total_users,
    COUNT(DISTINCT CASE WHEN status = 'active' THEN user_id END) as active_users,
    COUNT(DISTINCT CASE WHEN updated_at > CURRENT_TIMESTAMP - INTERVAL '1 hour' THEN user_id END) as users_last_hour,
    COUNT(DISTINCT CASE WHEN updated_at > CURRENT_TIMESTAMP - INTERVAL '1 day' THEN user_id END) as users_last_day
FROM sessions;

-- ============================================================================
-- 视图 2: 消息统计 (v_message_stats)
-- ============================================================================

CREATE OR REPLACE VIEW v_message_stats AS
SELECT 
    user_id,
    session_id,
    COUNT(*) as total_messages,
    COUNT(CASE WHEN role = 'user' THEN 1 END) as user_messages,
    COUNT(CASE WHEN role = 'assistant' THEN 1 END) as assistant_messages,
    SUM(token_count) as total_tokens,
    MAX(created_at) as last_message_at
FROM messages
GROUP BY user_id, session_id;

-- ============================================================================
-- 函数 1: 更新 session 的 updated_at (触发器使用)
-- ============================================================================

CREATE OR REPLACE FUNCTION update_session_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE sessions 
    SET updated_at = CURRENT_TIMESTAMP, last_activity = CURRENT_TIMESTAMP
    WHERE session_id = NEW.session_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- 触发器 1: 消息插入时更新 session
-- ============================================================================

CREATE TRIGGER trigger_update_session_on_message
AFTER INSERT ON messages
FOR EACH ROW
EXECUTE FUNCTION update_session_timestamp();

-- ============================================================================
-- 函数 2: 自动清理过期会话
-- ============================================================================

CREATE OR REPLACE FUNCTION cleanup_expired_sessions()
RETURNS void AS $$
BEGIN
    DELETE FROM sessions WHERE expires_at < CURRENT_TIMESTAMP AND status = 'expired';
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- 性能优化: 分区表 (可选 - 针对大规模)
-- ============================================================================

-- 如果消息表过大，可按日期分区
-- 示例: 每月一个分区
-- ALTER TABLE messages PARTITION BY RANGE (DATE_TRUNC('month', created_at));

-- ============================================================================
-- 默认数据
-- ============================================================================

-- 插入系统用户档案 (可选)
-- INSERT INTO user_profiles (user_id, name, language) 
-- VALUES ('system', 'System', 'zh-CN')
-- ON CONFLICT DO NOTHING;

-- ============================================================================
-- 权限配置
-- ============================================================================

GRANT USAGE ON SCHEMA nalin TO postgres;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA nalin TO postgres;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA nalin TO postgres;

-- ============================================================================
-- 完成
-- ============================================================================

SELECT NOW() as initialization_completed;
