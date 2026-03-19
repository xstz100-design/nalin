#!/bin/bash

# ============================================================================
# AWorld 完整系统部署脚本
# 
# 功能:
#   1. 检查系统依赖 (Docker, Docker Compose, Python 3.11+, Node.js 18+)
#   2. 验证配置文件
#   3. 构建和启动所有容器
#   4. 运行初始化检查
#   5. 显示系统状态
#
# 使用:
#   chmod +x deploy_system.sh
#   ./deploy_system.sh [start|stop|restart|logs|status]
#
# ============================================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ============================================================================
# 函数定义
# ============================================================================

print_header() {
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC} $1"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
}

print_success() {
    echo -e "${GREEN}✅${NC} $1"
}

print_error() {
    echo -e "${RED}❌${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠️${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ️${NC} $1"
}

# ============================================================================
# 检查依赖
# ============================================================================

check_dependencies() {
    print_header "检查系统依赖"
    
    # 检查 Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker 未安装，请访问 https://docs.docker.com/get-docker/"
        exit 1
    fi
    docker_version=$(docker --version)
    print_success "Docker 已安装: $docker_version"
    
    # 检查 Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose 未安装，请访问 https://docs.docker.com/compose/install/"
        exit 1
    fi
    compose_version=$(docker-compose --version)
    print_success "Docker Compose 已安装: $compose_version"
    
    # 检查磁盘空间
    available_space=$(df -BG . | awk 'NR==2 {print $4}' | sed 's/G//')
    if [ "$available_space" -lt 20 ]; then
        print_warning "磁盘空间不足 (${available_space}GB)，建议至少 20GB"
    else
        print_success "磁盘空间充足 (${available_space}GB)"
    fi
    
    echo ""
}

# ============================================================================
# 验证配置文件
# ============================================================================

check_config_files() {
    print_header "验证配置文件"
    
    local required_files=(
        "docker-compose-production.yml"
        "nginx.conf"
        "init_db.sql"
    )
    
    for file in "${required_files[@]}"; do
        if [ -f "$file" ]; then
            print_success "配置文件存在: $file"
        else
            print_error "配置文件缺失: $file"
            exit 1
        fi
    done
    
    echo ""
}

# ============================================================================
# 启动系统
# ============================================================================

start_system() {
    print_header "启动 AWorld 系统"
    
    print_info "拉取最新镜像..."
    docker-compose -f docker-compose-production.yml pull || true
    
    print_info "构建自定义镜像..."
    docker-compose -f docker-compose-production.yml build
    
    print_info "启动容器..."
    docker-compose -f docker-compose-production.yml up -d
    
    print_success "系统启动命令已执行"
    print_info "等待服务启动 (约 10-15 秒)..."
    sleep 15
    
    # 检查服务健康状态
    check_services_health
    
    echo ""
}

# ============================================================================
# 停止系统
# ============================================================================

stop_system() {
    print_header "停止 AWorld 系统"
    
    print_info "停止所有容器..."
    docker-compose -f docker-compose-production.yml down
    
    print_success "系统已停止"
    echo ""
}

# ============================================================================
# 重启系统
# ============================================================================

restart_system() {
    print_header "重启 AWorld 系统"
    
    stop_system
    sleep 5
    start_system
    
    echo ""
}

# ============================================================================
# 检查服务健康状态
# ============================================================================

check_services_health() {
    print_header "检查服务健康状态"
    
    local services=(
        "aworld-redis:6379"
        "aworld-postgres:5432"
        "aworld-nginx:80"
        "aworld-nalin-1:8002"
        "aworld-nalin-2:8003"
        "aworld-nalin-3:8004"
        "aworld-clawbot:3000"
    )
    
    for service in "${services[@]}"; do
        local container=$(echo "$service" | cut -d: -f1)
        local port=$(echo "$service" | cut -d: -f2)
        
        if docker ps | grep -q "$container"; then
            print_success "$container 正在运行"
            
            # 尝试连接到服务端口
            if timeout 2 bash -c "echo >/dev/tcp/localhost/$port" 2>/dev/null; then
                print_success "  └─ 端口 $port 响应正常"
            else
                print_warning "  └─ 端口 $port 暂未响应 (可能在初始化中)"
            fi
        else
            print_error "$container 未运行"
        fi
    done
    
    echo ""
}

# ============================================================================
# 显示系统状态
# ============================================================================

show_status() {
    print_header "系统状态"
    
    echo -e "${BLUE}容器状态:${NC}"
    docker-compose -f docker-compose-production.yml ps
    
    echo ""
    echo -e "${BLUE}资源使用:${NC}"
    docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"
    
    echo ""
    echo -e "${BLUE}网络配置:${NC}"
    echo "  Nginx 负载均衡: http://localhost:8001"
    echo "  Clawbot: http://localhost:3000"
    echo "  Redis: localhost:6379"
    echo "  PostgreSQL: localhost:5432"
    echo "  Nalin 实例 1: http://localhost:8002"
    echo "  Nalin 实例 2: http://localhost:8003"
    echo "  Nalin 实例 3: http://localhost:8004"
    
    echo ""
}

# ============================================================================
# 显示日志
# ============================================================================

show_logs() {
    local service=$1
    
    if [ -z "$service" ]; then
        print_header "系统日志"
        docker-compose -f docker-compose-production.yml logs -f --tail=100
    else
        print_header "日志: $service"
        docker-compose -f docker-compose-production.yml logs -f "$service" --tail=100
    fi
}

# ============================================================================
# 测试 API 端点
# ============================================================================

test_api() {
    print_header "测试 API 端点"
    
    local api_url="http://localhost:8001"
    
    # 测试健康检查
    print_info "测试健康检查..."
    if curl -s "$api_url/health" > /dev/null; then
        print_success "健康检查正常"
    else
        print_error "健康检查失败"
    fi
    
    # 测试聊天端点
    print_info "测试聊天端点..."
    response=$(curl -s -X POST "$api_url/chat" \
        -H "Content-Type: application/json" \
        -d '{
            "user_id": "test_user_123",
            "message": "你好"
        }')
    
    if echo "$response" | grep -q "success"; then
        print_success "聊天端点正常"
        print_info "响应: $response"
    else
        print_error "聊天端点失败"
        print_error "响应: $response"
    fi
    
    echo ""
}

# ============================================================================
# 显示帮助
# ============================================================================

show_help() {
    cat <<EOF
${BLUE}AWorld 系统部署脚本${NC}

用法: ./deploy_system.sh [命令] [选项]

命令:
    start       启动系统 (默认)
    stop        停止系统
    restart     重启系统
    status      显示系统状态
    logs [服务] 显示日志 (可选指定服务名)
    test        测试 API 端点
    help        显示此帮助信息

示例:
    ./deploy_system.sh start
    ./deploy_system.sh logs aworld-nalin-1
    ./deploy_system.sh test
    ./deploy_system.sh restart

${BLUE}服务名列表:${NC}
    - aworld-redis
    - aworld-postgres
    - aworld-nginx
    - aworld-nalin-1
    - aworld-nalin-2
    - aworld-nalin-3
    - aworld-clawbot

${BLUE}端口映射:${NC}
    - Nginx (负载均衡): 8001
    - Clawbot: 3000
    - Nalin 实例 1: 8002
    - Nalin 实例 2: 8003
    - Nalin 实例 3: 8004
    - Redis: 6379
    - PostgreSQL: 5432

${BLUE}快速开始:${NC}
    1. chmod +x deploy_system.sh
    2. ./deploy_system.sh start
    3. ./deploy_system.sh test
    4. ./deploy_system.sh status

EOF
}

# ============================================================================
# 主程序
# ============================================================================

main() {
    local command="${1:-start}"
    local option="$2"
    
    case "$command" in
        start)
            check_dependencies
            check_config_files
            start_system
            show_status
            test_api
            ;;
        stop)
            stop_system
            ;;
        restart)
            restart_system
            ;;
        status)
            show_status
            ;;
        logs)
            show_logs "$option"
            ;;
        test)
            test_api
            ;;
        help)
            show_help
            ;;
        *)
            print_error "未知命令: $command"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# 执行主程序
main "$@"
