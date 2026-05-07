<template>
  <div class="welcome-screen">
    <div class="welcome-icon">🚀</div>
    <h1 class="welcome-title">欢迎使用 DataMind</h1>
    <p class="welcome-desc">智能数据分析平台，通过自然语言或拖拽操作，轻松完成从数据导入到报告生成的全流程分析</p>
    <div class="quick-actions">
      <div class="quick-action-card" @click="$router.push('/import')">
        <div class="quick-action-icon">📊</div>
        <h3>导入数据</h3>
        <p>支持Excel、CSV、JSON、API等多种数据源导入</p>
      </div>
      <div class="quick-action-card" @click="$router.push('/assistant')">
        <div class="quick-action-icon">🤖</div>
        <h3>AI智能分析</h3>
        <p>用自然语言描述需求，AI自动完成分析</p>
      </div>
      <div class="quick-action-card" @click="$router.push('/analysis')">
        <div class="quick-action-icon">📈</div>
        <h3>数据分析</h3>
        <p>拖拽式操作，灵活配置分析维度</p>
      </div>
    </div>
    <div class="stats-section">
      <h3>数据概览</h3>
      <div class="stats-grid">
        <div class="stat-card"><div class="stat-icon blue">📁</div><div class="stat-value">{{ stats.files }}</div><div class="stat-label">数据文件</div></div>
        <div class="stat-card"><div class="stat-icon green">📊</div><div class="stat-value">{{ stats.records.toLocaleString() }}</div><div class="stat-label">数据记录</div></div>
        <div class="stat-card"><div class="stat-icon yellow">🔄</div><div class="stat-value">{{ stats.projects }}</div><div class="stat-label">项目数</div></div>
        <div class="stat-card"><div class="stat-icon purple">✅</div><div class="stat-value">{{ stats.quality }}%</div><div class="stat-label">数据质量</div></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
const stats = ref({ files: 1258, records: 86542, projects: 12, quality: 98 })
</script>

<style scoped>
.welcome-screen { max-width: 1200px; margin: 0 auto; }
.welcome-icon { width: 80px; height: 80px; background: #eef2ff; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 36px; margin: 0 auto 24px; }
.welcome-title { font-size: 28px; font-weight: 700; text-align: center; margin-bottom: 12px; }
.welcome-desc { font-size: 16px; color: #6b7280; text-align: center; margin-bottom: 32px; max-width: 600px; margin-left: auto; margin-right: auto; }
.quick-actions { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 48px; }
.quick-action-card { padding: 24px; border: 2px solid #e5e7eb; border-radius: 12px; cursor: pointer; transition: all 0.3s; text-align: left; }
.quick-action-card:hover { border-color: #4f46e5; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1); transform: translateY(-2px); }
.quick-action-icon { width: 48px; height: 48px; background: #eef2ff; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; margin-bottom: 16px; }
.quick-action-title { font-size: 16px; font-weight: 600; margin-bottom: 8px; }
.quick-action-desc { font-size: 14px; color: #6b7280; }
.stats-section h3 { font-size: 18px; font-weight: 600; margin-bottom: 16px; }
.stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }
.stat-card { background: white; border-radius: 12px; padding: 20px; border: 1px solid #e5e7eb; }
.stat-icon { width: 40px; height: 40px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 12px; }
.stat-icon.blue { background: #dbeafe; } .stat-icon.green { background: #d1fae5; } .stat-icon.yellow { background: #fef3c7; } .stat-icon.purple { background: #ede9fe; }
.stat-value { font-size: 28px; font-weight: 700; margin-bottom: 4px; }
.stat-label { font-size: 14px; color: #6b7280; }
</style>
