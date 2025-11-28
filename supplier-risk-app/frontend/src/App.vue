<template>
  <div class="app-container">
    <div class="app-background"></div>
    
    <header class="app-header">
      <div class="header-content">
        <div class="logo">
          <h1 class="gradient-text">TenderMind</h1>
        </div>
        <el-text class="tagline" type="info">
          Система оценки рисков поставщиков государственных закупок
        </el-text>
      </div>
    </header>

    <main class="app-main">
      <el-container>
        <el-main>
          <SearchBar @select-supplier="handleSupplierSelect" />
          
          <!-- Modal for supplier details -->
          <el-dialog
            v-model="dialogVisible"
            :title="selectedBin ? `БИН: ${selectedBin}` : ''"
            width="90%"
            :close-on-click-modal="false"
            class="supplier-dialog"
          >
            <SupplierCard 
              v-if="selectedBin" 
              :bin="selectedBin" 
              :key="selectedBin"
            />
          </el-dialog>
        </el-main>
      </el-container>
    </main>

    <footer class="app-footer">
      <el-divider />
      <el-text type="info">Форте Хакатон 2024 | Powered by FastAPI, Vue 3 & Element Plus</el-text>
    </footer>

    <el-backtop :right="40" :bottom="40">
      <div class="backtop-button">
        <el-icon><Top /></el-icon>
      </div>
    </el-backtop>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { PieChart, Top } from '@element-plus/icons-vue'
import SearchBar from './components/SearchBar.vue'
import SupplierCard from './components/SupplierCard.vue'

const selectedBin = ref(null)
const dialogVisible = ref(false)

const handleSupplierSelect = (bin) => {
  selectedBin.value = bin
  dialogVisible.value = true
}
</script>

<style lang="scss">
@use './styles/variables.scss' as *;

.app-container {
  min-height: 100vh;
  position: relative;
  overflow-x: hidden;
}

.app-background {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: 
    radial-gradient(circle at 20% 50%, rgba(102, 126, 234, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 80% 80%, rgba(118, 75, 162, 0.1) 0%, transparent 50%),
    $dark-bg;
  z-index: -1;
}

.app-header {
  padding: 3rem 2rem 2rem 2rem;
  
  .header-content {
    max-width: 1200px;
    margin: 0 auto;
    
    .logo {
      margin-bottom: 1rem;
      
      h1 {
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
      }
    }
    
    .tagline {
      font-size: 1.1rem;
      display: block;
    }
  }
}

.app-main {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem 4rem 2rem;
}

.app-footer {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
  text-align: center;
}

.backtop-button {
  width: 50px;
  height: 50px;
  background: $gradient-primary;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: $shadow-lg;
  transition: all $transition-normal;
  
  &:hover {
    transform: scale(1.1);
    box-shadow: $shadow-glow;
  }
  
  .el-icon {
    font-size: 1.5rem;
    color: white;
  }
}

.supplier-dialog {
  :deep(.el-overlay) {
    background-color: rgba(10, 14, 39, 0.85);
  }
  
  :deep(.el-dialog) {
    background: transparent;
    border: none;
    box-shadow: none;
  }
  
  :deep(.el-dialog__header) {
    background: $card-bg;
    border-bottom: 1px solid $border-color;
    padding: 1.5rem;
  }
  
  :deep(.el-dialog__title) {
    color: $text-primary;
    font-size: 1.25rem;
    font-weight: 600;
  }
  
  :deep(.el-dialog__body) {
    background: $dark-bg;
    padding: 1.5rem;
  }
}
</style>
