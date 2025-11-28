<template>
  <div class="supplier-details">
    <el-skeleton v-if="loading" :rows="8" animated />

    <div v-else-if="supplier" class="detail-container">
      <!-- Header -->
      <el-card class="header-card glass-effect">
        <div class="supplier-header">
          <div class="header-left">
            <el-icon class="company-icon"><OfficeBuilding /></el-icon>
            <div class="company-info">
              <h2>{{ supplier.supplier_info.name_rus }}</h2>
              <el-text class="bin-text" type="info">БИН: {{ supplier.supplier_info.bin }}</el-text>
            </div>
          </div>
          <el-tag :type="riskTagType" size="large" effect="dark" class="risk-tag">
            {{ riskLevelText }}
          </el-tag>
        </div>
      </el-card>

      <!-- Main Info Stats -->
      <div class="stats-grid">
        <el-card class="stat-card glass-effect">
          <el-statistic title="Опыт на рынке" :value="supplier.supplier_info.years_on_market" suffix="лет">
            <template #prefix>
              <el-icon><Calendar /></el-icon>
            </template>
          </el-statistic>
        </el-card>

        <el-card class="stat-card glass-effect">
          <el-statistic title="Процент побед" :value="(supplier.supplier_info.winRate * 100).toFixed(1)" suffix="%">
            <template #prefix>
              <el-icon><TrophyBase /></el-icon>
            </template>
          </el-statistic>
        </el-card>

        <el-card class="stat-card glass-effect">
          <el-statistic title="Демпинг" :value="(supplier.supplier_info.dumping_ratio * 100).toFixed(1)" suffix="%">
            <template #prefix>
              <el-icon><TrendCharts /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </div>

      <!-- Tabs for Risks and AI -->
      <div class="tabs-container">
        <div class="aws-tabs">
          <button 
            class="aws-tab" 
            :class="{ active: activeTab === 'risks' }"
            @click="activeTab = 'risks'"
          >
            Анализ рисков
          </button>
          <button 
            class="aws-tab" 
            :class="{ active: activeTab === 'ai' }"
            @click="activeTab = 'ai'"
          >
            AI анализ
          </button>
        </div>
        
        <div class="tab-content">
          <div v-if="activeTab === 'risks'" class="tab-pane">
            <div class="risks-list">
              <div v-for="(risk, key) in supplier.risks" :key="key" class="risk-item">
                <div class="risk-header">
                  <span class="risk-name">{{ getRiskName(key) }}</span>
                  <el-tag :type="getRiskTagType(risk.level)" size="small">
                    {{ getRiskLevelLabel(risk.level) }}
                  </el-tag>
                </div>
                <el-text class="risk-description" type="info">{{ risk.description }}</el-text>
                <el-progress
                  :percentage="risk.score * 100"
                  :color="getRiskColor(risk.level)"
                  :stroke-width="8"
                  :show-text="false"
                />
              </div>
            </div>
          </div>

          <div v-else-if="activeTab === 'ai'" class="tab-pane">
            <div v-if="aiLoading" class="ai-loading">
              <el-icon class="rotating"><Loading /></el-icon>
              <el-text>Генерация AI анализа...</el-text>
            </div>

            <div v-else-if="aiAssessment" class="ai-content" v-html="aiAssessment"></div>

            <el-empty
              v-else
              description="AI анализ будет загружен автоматически"
              :image-size="100"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { marked } from 'marked'
import {
  OfficeBuilding,
  Calendar,
  TrophyBase,
  TrendCharts,
  Loading
} from '@element-plus/icons-vue'
import { getSupplierAssessment } from '../services/api'

const props = defineProps({
  bin: {
    type: String,
    required: true
  }
})

const supplier = ref(null)
const loading = ref(false)
const aiLoading = ref(false)
const aiAssessment = ref(null)
const activeTab = ref('risks')

const riskLevelText = computed(() => {
  if (!supplier.value) return ''
  const level = supplier.value.overall_risk_level
  return {
    low: 'Низкий риск',
    medium: 'Средний риск',
    high: 'Высокий риск'
  }[level] || level
})

const riskTagType = computed(() => {
  if (!supplier.value) return 'info'
  const level = supplier.value.overall_risk_level
  return {
    low: 'success',
    medium: 'warning',
    high: 'danger'
  }[level] || 'info'
})

const getRiskName = (key) => {
  const names = {
    dumping: 'Демпинг',
    overdue: 'Просрочки',
    reject: 'Отклонения',
    overprice: 'Завышение цен',
    experience: 'Опыт работы',
    bad_flag: 'Критические флаги',
    price_instability: 'Нестабильность цен'
  }
  return names[key] || key
}

const getRiskTagType = (level) => {
  return {
    low: 'success',
    medium: 'warning',
    high: 'danger'
  }[level] || 'info'
}

const getRiskLevelLabel = (level) => {
  return {
    low: 'Низкий',
    medium: 'Средний',
    high: 'Высокий'
  }[level] || level
}

const getRiskColor = (level) => {
  return {
    low: '#00c851',
    medium: '#ffbb33',
    high: '#ff4444'
  }[level] || '#33b5e5'
}

const loadSupplier = async () => {
  loading.value = true
  supplier.value = null
  aiAssessment.value = null
  activeTab.value = 'risks'

  try {
    const data = await getSupplierAssessment(props.bin)
    supplier.value = data
    
    // Automatically render AI analysis if available
    if (data.ai_assessment) {
      aiAssessment.value = marked(data.ai_assessment)
    }
  } catch (err) {
    console.error('Ошибка при загрузке данных поставщика:', err)
  } finally {
    loading.value = false
  }
}

watch(() => props.bin, () => {
  loadSupplier()
}, { immediate: true })
</script>

<style scoped lang="scss">
@use '../styles/variables.scss' as *;

.supplier-details {
  animation: fadeIn 0.6s ease;
}

.detail-container {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.header-card {
  border-radius: $radius-xl;
  
  .supplier-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
    
    .header-left {
      display: flex;
      align-items: center;
      gap: 1.5rem;
      
      .company-icon {
        font-size: 3rem;
        color: $primary-color;
      }
      
      .company-info {
        h2 {
          margin: 0 0 0.5rem 0;
          font-size: 1.75rem;
          font-weight: 700;
          color: $text-primary;
        }
        
        .bin-text {
          font-size: 0.95rem;
          font-family: 'Monaco', 'Courier New', monospace;
        }
      }
    }
    
    .risk-tag {
      font-size: 1rem;
      padding: 0.75rem 1.5rem;
      font-weight: 700;
    }
  }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.stat-card {
  border-radius: $radius-lg;
  transition: all $transition-normal;
  
  &:hover {
    transform: translateY(-4px);
    box-shadow: $shadow-lg;
  }
  
  :deep(.el-statistic__head) {
    color: $text-secondary;
    font-size: 0.875rem;
    margin-bottom: 0.5rem;
  }
  
  :deep(.el-statistic__content) {
    color: $text-primary;
    font-size: 1.75rem;
    font-weight: 700;
  }
}

.tabs-container {
  margin-top: 2rem;
}

.aws-tabs {
  display: flex;
  gap: 0;
  border-bottom: 2px solid $border-color;
  margin-bottom: 2rem;
}

.aws-tab {
  background: transparent;
  border: none;
  color: $text-secondary;
  font-size: 0.95rem;
  font-weight: 600;
  padding: 0.875rem 1.5rem;
  cursor: pointer;
  position: relative;
  transition: all $transition-fast;
  border-bottom: 2px solid transparent;
  margin-bottom: -2px;
  
  &:hover {
    color: $primary-light;
    background: rgba(102, 126, 234, 0.05);
  }
  
  &.active {
    color: $primary-color;
    border-bottom-color: $primary-color;
    background: rgba(102, 126, 234, 0.08);
  }
}

.tab-content {
  animation: fadeIn 0.2s ease-in;
}

.tab-pane {
  animation: slideIn 0.25s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideIn {
  from {
    transform: translateY(10px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.risks-list {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  max-height: 500px;
  overflow-y: auto;
  padding-right: 0.5rem;
}

.risk-item {
  padding: 1rem;
  background: rgba(255, 255, 255, 0.02);
  border-radius: $radius-md;
  border: 1px solid $border-color;
  transition: all $transition-fast;
  
  &:hover {
    background: rgba(255, 255, 255, 0.04);
    border-color: $primary-light;
  }
  
  .risk-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.5rem;
    
    .risk-name {
      font-weight: 600;
      font-size: 1rem;
      color: #0a013b;
    }
  }
  
  .risk-description {
    display: block;
    margin-bottom: 0.75rem;
    font-size: 0.875rem;
    color: #4692f5 !important;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.6);
  }
}

.ai-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  padding: 3rem;
  
  .rotating {
    font-size: 3rem;
    color: $primary-color;
    animation: rotate 1s linear infinite;
  }
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.ai-content {
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.03);
  border-radius: $radius-lg;
  border: 1px solid $border-color;
  line-height: 1.8;
  color: #e2e8f0;
  
  :deep(h1), :deep(h2), :deep(h3) {
    color: #070658;
    margin-top: 1.5rem;
    margin-bottom: 0.75rem;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
  }
  
  :deep(h1) {
    font-size: 1.75rem;
  }
  
  :deep(h2) {
    font-size: 1.5rem;
  }
  
  :deep(h3) {
    font-size: 1.25rem;
  }
  
  :deep(p) {
    margin-bottom: 1rem;
    color: #040608;
  }
  
  :deep(ul), :deep(ol) {
    margin-left: 1.5rem;
    margin-bottom: 1rem;
    
    li {
      margin-bottom: 0.5rem;
      color: #cbd5e0;
    }
  }
  
  :deep(strong) {
    color: #ffffff;
    font-weight: 600;
  }
  
  :deep(code) {
    background: $card-hover;
    padding: 0.2rem 0.4rem;
    border-radius: $radius-sm;
    font-family: 'Monaco', 'Courier New', monospace;
    font-size: 0.875rem;
    color: #a0aec0;
  }
}
</style>
