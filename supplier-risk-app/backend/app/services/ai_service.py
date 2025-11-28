from openai import OpenAI
from app.config import settings
from app.services.risk_calculator import RiskCalculator
import pandas as pd

class AIService:
    """Handles AI-powered supplier assessment using OpenAI"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.risk_calculator = RiskCalculator()
    
    def assess_supplier(self, supplier_data: pd.Series) -> str:
        """
        Generate AI assessment for a supplier
        
        Args:
            supplier_data: Pandas Series with supplier information
            
        Returns:
            AI-generated assessment text
        """
        # Calculate all risks
        risks = self.risk_calculator.calculate_all_risks(supplier_data)
        
        # Build the prompt
        prompt = self._build_assessment_prompt(supplier_data, risks)
        
        # Call OpenAI API
        response = self.client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Ты - эксперт по анализу рисков поставщиков государственных закупок. "
                               "Давай краткий и профессиональный анализ."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=800
        )
        
        return response.choices[0].message.content
    
    def _build_assessment_prompt(self, supplier_data: pd.Series, risks: dict) -> str:
        """Build the prompt for OpenAI"""
        prompt = f"""Проанализируй поставщика по следующим данным:

**Общая информация:**
- БИН: {supplier_data.get('bin', 'Н/Д')}
- Название: {supplier_data.get('name_rus', 'Н/Д')}
- Опыт на рынке: {supplier_data.get('years_on_market', 0)} лет
- Процент побед: {supplier_data.get('winRate', 0) * 100:.1f}%

**Метрики рисков:**
1. Демпинг: {risks['dumping'][1]} (риск: {risks['dumping'][0]:.2f})
2. Просрочки: {risks['overdue'][1]} (риск: {risks['overdue'][0]:.2f})
3. Отклонения: {risks['reject'][1]} (риск: {risks['reject'][0]:.2f})
4. Завышение цен: {risks['overprice'][1]} (риск: {risks['overprice'][0]:.2f})
5. Опыт: {risks['experience'][1]} (риск: {risks['experience'][0]:.2f})
6. Критические флаги: {risks['bad_flag'][1]} (риск: {risks['bad_flag'][0]:.2f})
7. Нестабильность цен: {risks['price_instability'][1]} (риск: {risks['price_instability'][0]:.2f})

**Дополнительные данные:**
- Частота завышения цен: {supplier_data.get('overprice_frequency', 0) * 100:.1f}%
- Частота занижения цен: {supplier_data.get('underprice_frequency', 0) * 100:.1f}%

Дай краткий анализ рисков (3-4 абзаца):
1. Общая оценка надежности
2. Основные риски
3. Рекомендации по работе с этим поставщиком"""

        return prompt

# Global instance
ai_service = AIService()
