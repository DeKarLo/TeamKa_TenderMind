import pandas as pd
from typing import Dict, Tuple

class RiskCalculator:
    """Calculates various risk metrics for suppliers"""
    
    @staticmethod
    def dumping_risk(dumping_ratio: float) -> Tuple[float, str]:
        """Calculate dumping risk based on dumping ratio"""
        if dumping_ratio >= 0.7:
            return 0.9, "Критический уровень демпинга"
        elif dumping_ratio >= 0.5:
            return 0.7, "Высокий уровень демпинга"
        elif dumping_ratio >= 0.3:
            return 0.5, "Средний уровень демпинга"
        else:
            return 0.2, "Низкий уровень демпинга"
    
    @staticmethod
    def overdue_risk(act_overdue: float) -> Tuple[float, str]:
        """Calculate overdue risk based on act overdue percentage"""
        if act_overdue >= 0.5:
            return 0.9, "Критически высокий процент просрочек"
        elif act_overdue >= 0.3:
            return 0.7, "Высокий процент просрочек"
        elif act_overdue >= 0.15:
            return 0.5, "Средний процент просрочек"
        else:
            return 0.2, "Низкий процент просрочек"
    
    @staticmethod
    def reject_risk(reject_rate: float) -> Tuple[float, str]:
        """Calculate rejection risk based on reject rate"""
        if reject_rate >= 0.4:
            return 0.9, "Критически высокий процент отклонений"
        elif reject_rate >= 0.25:
            return 0.7, "Высокий процент отклонений"
        elif reject_rate >= 0.15:
            return 0.5, "Средний процент отклонений"
        else:
            return 0.2, "Низкий процент отклонений"
    
    @staticmethod
    def overprice_risk(overprice_freq: float) -> Tuple[float, str]:
        """Calculate overprice risk"""
        if overprice_freq >= 0.6:
            return 0.8, "Часто завышает цены"
        elif overprice_freq >= 0.4:
            return 0.6, "Периодически завышает цены"
        elif overprice_freq >= 0.2:
            return 0.4, "Иногда завышает цены"
        else:
            return 0.2, "Редко завышает цены"
    
    @staticmethod
    def experience_risk(years_on_market: int) -> Tuple[float, str]:
        """Calculate experience risk based on years on market"""
        if years_on_market < 1:
            return 0.8, "Очень малый опыт работы"
        elif years_on_market < 3:
            return 0.6, "Малый опыт работы"
        elif years_on_market < 5:
            return 0.4, "Средний опыт работы"
        else:
            return 0.2, "Большой опыт работы"
    
    @staticmethod
    def bad_flag_risk(bad_flag: int) -> Tuple[float, str]:
        """Calculate bad flag risk"""
        if bad_flag == 1:
            return 0.95, "Критический флаг поставщика!"
        else:
            return 0.0, "Нет критических флагов"
    
    @staticmethod
    def price_instability(overprice_freq: float, underprice_freq: float) -> Tuple[float, str]:
        """Calculate price instability risk"""
        instability = overprice_freq + underprice_freq
        if instability >= 1.0:
            return 0.7, "Высокая нестабильность цен"
        elif instability >= 0.6:
            return 0.5, "Средняя нестабильность цен"
        elif instability >= 0.3:
            return 0.3, "Умеренная нестабильность цен"
        else:
            return 0.1, "Стабильные цены"
    
    @classmethod
    def calculate_all_risks(cls, supplier_data: pd.Series) -> Dict[str, Tuple[float, str]]:
        """Calculate all risks for a supplier"""
        return {
            "dumping": cls.dumping_risk(supplier_data.get("dumping_ratio", 0)),
            "overdue": cls.overdue_risk(supplier_data.get("act_overdue", 0)),
            "reject": cls.reject_risk(supplier_data.get("reject_rate", 0)),
            "overprice": cls.overprice_risk(supplier_data.get("overprice_frequency", 0)),
            "experience": cls.experience_risk(supplier_data.get("years_on_market", 0)),
            "bad_flag": cls.bad_flag_risk(supplier_data.get("bad_flag", 0)),
            "price_instability": cls.price_instability(
                supplier_data.get("overprice_frequency", 0),
                supplier_data.get("underprice_frequency", 0)
            )
        }
    
    @staticmethod
    def risk_level(score: float) -> str:
        """Determine risk level from score"""
        if score >= 0.7:
            return "high"
        elif score >= 0.4:
            return "medium"
        else:
            return "low"
