#!/usr/bin/env node
/**
 * OpenClaw + Nalin Integration
 * 将Nalin作为OpenClaw的AI后端
 */

const axios = require('axios');

class NalinBackend {
  constructor(config = {}) {
    this.nalinUrl = config.nalinUrl || 'http://localhost:8002';
    this.sessions = new Map(); // user_id -> session data
  }

  async initialize() {
    try {
      const response = await axios.get(`${this.nalinUrl}/`);
      console.log(`✅ Nalin API connected: ${response.data.service}`);
      return true;
    } catch (error) {
      console.error(`❌ Nalin API unreachable: ${error.message}`);
      console.error(`   Make sure to start: python -m aworld.examples.nalin_chatbot.nalin_api_simple`);
      return false;
    }
  }

  async chat(userId, message, context = {}) {
    try {
      const response = await axios.post(`${this.nalinUrl}/chat`, {
        user_id: userId,
        message: message,
        user_name: context.userName || userId
      }, {
        timeout: 30000
      });

      if (response.status === 200) {
        const data = response.data;
        return {
          response: data.response,
          qualityScore: data.quality_score,
          timestamp: data.timestamp
        };
      }

      throw new Error(`Nalin API error: ${response.status}`);
    } catch (error) {
      console.error(`Nalin chat error: ${error.message}`);
      return {
        response: "I'm having trouble thinking right now. Please try again in a moment.",
        error: error.message
      };
    }
  }

  async getProfile(userId) {
    try {
      const response = await axios.get(`${this.nalinUrl}/profile/${userId}`);
      return response.data;
    } catch (error) {
      return null;
    }
  }

  async getStats() {
    try {
      const response = await axios.get(`${this.nalinUrl}/stats`);
      return response.data;
    } catch (error) {
      return null;
    }
  }

  async clearSession(userId) {
    try {
      await axios.delete(`${this.nalinUrl}/session/${userId}`);
      this.sessions.delete(userId);
      return true;
    } catch (error) {
      return false;
    }
  }
}

// OpenClaw Agent接口
class NalinAgent {
  constructor(backend) {
    this.backend = backend;
  }

  async handleMessage(message, context) {
    const userId = context.sender || context.userId || 'unknown';
    const userName = context.senderName || context.userName;

    console.log(`📱 Message from ${userName || userId}: ${message.substring(0, 50)}...`);

    const result = await this.backend.chat(userId, message, {
      userName: userName,
      channel: context.channel
    });

    console.log(`🌸 Nalin: ${result.response.substring(0, 50)}...`);
    if (result.qualityScore) {
      console.log(`📊 Quality: ${result.qualityScore.toFixed(2)}/10`);
    }

    return result.response;
  }

  async handleCommand(command, args, context) {
    switch (command) {
      case '/status':
        const stats = await this.backend.getStats();
        return stats ? `Active users: ${stats.active_users}\nAverage quality: ${stats.avg_quality?.toFixed(2) || 'N/A'}` : 'Stats unavailable';

      case '/reset':
      case '/new':
        const userId = context.sender || context.userId;
        await this.backend.clearSession(userId);
        return 'Session reset! Starting fresh.';

      case '/profile':
        const profile = await this.backend.getProfile(context.sender || context.userId);
        return profile ? `Name: ${profile.name}\nLocation: ${profile.location || 'Unknown'}` : 'No profile found';

      default:
        return null;
    }
  }
}

// Export for OpenClaw
module.exports = {
  NalinBackend,
  NalinAgent,

  // OpenClaw plugin interface
  async createAgent(config) {
    const backend = new NalinBackend(config.nalin || {});
    const initialized = await backend.initialize();
    
    if (!initialized) {
      throw new Error('Failed to initialize Nalin backend');
    }

    return new NalinAgent(backend);
  }
};

// CLI test mode
if (require.main === module) {
  (async () => {
    const backend = new NalinBackend();
    await backend.initialize();

    const agent = new NalinAgent(backend);
    
    // Test conversation
    const response = await agent.handleMessage('Hello! How are you?', {
      sender: 'test_user',
      senderName: 'Test User'
    });

    console.log('\n=== Test Result ===');
    console.log(response);
  })();
}
