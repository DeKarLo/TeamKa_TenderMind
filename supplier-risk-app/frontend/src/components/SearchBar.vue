<template>
  <div class="search-section">
    <div class="search-container glass-effect">
      <div class="search-header">
        <h2 class="gradient-text">Поиск поставщиков</h2>
      </div>
      
      <el-form @submit.prevent="handleSearch">
        <div class="search-input-wrapper">
          <el-input
            v-model="searchQuery"
            placeholder="Введите запрос: строительные материалы, IT услуги, медоборудование..."
            size="large"
            clearable
            @keyup.enter="handleSearch"
            class="search-input"
          />
          <el-button
            type="primary"
            :loading="loading"
            :disabled="!searchQuery.trim()"
            @click="handleSearch"
            size="large"
            class="search-button"
          >
            Найти
          </el-button>
        </div>
        
        <div class="search-options">
          <el-text type="info">Количество результатов:</el-text>
          <el-input-number
            v-model="topK"
            :min="1"
            :max="20"
            :disabled="loading"
            size="small"
          />
        </div>
      </el-form>
      
      <el-alert
        v-if="error"
        :title="error"
        type="error"
        :closable="true"
        show-icon
        @close="error = null"
        class="error-alert"
      />
    </div>

    <transition name="fade">
      <div v-if="results && results.bins.length > 0" class="results-section">
        <div class="results-header">
          <h3>Найдено: {{ results.count }} поставщиков</h3>
        </div>
        
        <div class="bins-grid">
          <el-card
            v-for="(bin, index) in results.bins"
            :key="bin"
            class="bin-card"
            shadow="hover"
            @click="$emit('select-supplier', bin)"
          >
            <div class="bin-card-content">
              <div class="bin-number">{{ index + 1 }}</div>
              <div class="bin-info">
                <el-text class="bin-label">БИН</el-text>
                <el-text class="bin-value" tag="b">{{ bin }}</el-text>
              </div>
              <el-icon class="arrow-icon"><Right /></el-icon>
            </div>
          </el-card>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Search, Document, Right } from '@element-plus/icons-vue'
import { searchSuppliers } from '../services/api'

const emit = defineEmits(['select-supplier'])

const searchQuery = ref('')
const topK = ref(5)
const loading = ref(false)
const results = ref(null)
const error = ref(null)

const handleSearch = async () => {
  if (!searchQuery.value.trim()) return

  loading.value = true
  error.value = null
  results.value = null

  try {
    const data = await searchSuppliers(searchQuery.value, topK.value)
    results.value = data
  } catch (err) {
    error.value = 'Ошибка при поиске. Проверьте подключение к серверу.'
    console.error(err)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
@use '../styles/variables.scss' as *;

.search-section {
  animation: fadeIn 0.6s ease;
  padding-bottom: 30px;
}

.search-container {
  padding: 2.5rem;
  border-radius: $radius-xl;
  margin-bottom: 2rem;
  
  .search-header {
    margin-bottom: 1.5rem;
    
    h2 {
      font-size: 1.75rem;
      font-weight: 700;
      margin: 0;
    }
  }
  
  .search-input-wrapper {
    display: flex;
    gap: 1rem;
    
    
    .search-input {
      flex: 1;
      
      :deep(.el-input__wrapper) {
        background-color: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid $border-color !important;
        
        &:hover {
          border-color: $primary-light !important;
        }
        
        &.is-focus {
          border-color: $primary-color !important;
          background-color: rgba(255, 255, 255, 0.12) !important;
        }
      }
    }
    
    .search-button {
      padding: 0 2.5rem;
      font-weight: 600;
    }
  }
  
  .search-options {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-top: 1rem;
  }
  
  .error-alert {
    margin-top: 1rem;
  }
}

.results-section {
  animation: slideInRight 0.5s ease;
  
  .results-header {
    margin-bottom: 1.5rem;
    
    h3 {
      font-size: 1.25rem;
      font-weight: 600;
      color: $text-primary;
      margin: 0;
    }
  }
}

.bins-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1rem;
}

.bin-card {
  cursor: pointer;
  border-radius: $radius-lg;
  transition: all $transition-normal;
  
  &:hover {
    border-color: $primary-color;
    box-shadow: $shadow-glow;
    
    .arrow-icon {
      transform: translateX(5px);
    }
  }
  
  .bin-card-content {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 0.5rem;
    
    .bin-number {
      min-width: 32px;
      height: 32px;
      border-radius: $radius-md;
      background: rgba(102, 126, 234, 0.15);
      border: 1px solid $primary-color;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 600;
      font-size: 0.9rem;
      color: $primary-color;
      flex-shrink: 0;
      padding: 0 0.5rem;
    }
    
    .bin-info {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
      
      .bin-label {
        font-size: 0.75rem;
        color: $text-muted;
        text-transform: uppercase;
        letter-spacing: 0.05em;
      }
      
      .bin-value {
        font-size: 1rem;
        font-family: 'Monaco', 'Courier New', monospace;
        color: $text-primary;
      }
    }
    
    .arrow-icon {
      font-size: 1.25rem;
      color: $text-secondary;
      transition: transform $transition-fast;
      flex-shrink: 0;
    }
  }
}
</style>
