"""
基金分析模块
计算基金各项指标并生成评分
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
from utils.indicators import (
    calculate_sharpe_ratio,
    calculate_max_drawdown,
    calculate_annualized_return,
    calculate_volatility,
    calculate_sortino_ratio,
    calculate_calmar_ratio,
    get_trend_signal,
    calculate_recent_performance
)
from src.data_fetcher import fund_fetcher


class FundAnalyzer:
    """基金分析器"""
    
    # 评分权重
    WEIGHTS = {
        'sharpe': 0.25,      # 夏普比率
        'max_drawdown': 0.20, # 最大回撤
        'annual_return': 0.20, # 年化收益
        'manager': 0.15,      # 基金经理
        'scale': 0.10,        # 基金规模
        'trend': 0.10,        # 近期趋势
    }
    
    def analyze_fund(self, fund_code: str) -> Optional[Dict]:
        """
        全面分析一只基金
        
        Args:
            fund_code: 基金代码
        
        Returns:
            分析结果字典
        """
        # 获取净值数据
        nav_data = fund_fetcher.get_fund_nav(fund_code, days=365)
        if nav_data is None or nav_data.empty:
            return None
        
        # 获取基金信息
        fund_info = fund_fetcher.get_fund_info(fund_code) or {}
        
        # 计算各项指标
        nav_series = nav_data['nav']
        returns = nav_series.pct_change().dropna()
        
        sharpe = calculate_sharpe_ratio(returns)
        max_dd = calculate_max_drawdown(nav_series)
        annual_return = calculate_annualized_return(nav_series)
        volatility = calculate_volatility(returns)
        sortino = calculate_sortino_ratio(returns)
        calmar = calculate_calmar_ratio(nav_series)
        trend = get_trend_signal(nav_series)
        recent_perf = calculate_recent_performance(nav_series, days=90)
        
        # 获取基金经理和规模
        manager = fund_fetcher.get_fund_manager(fund_code)
        scale = fund_fetcher.get_fund_scale(fund_code)
        
        # 计算各项得分
        scores = self._calculate_scores(
            sharpe=sharpe,
            max_drawdown=max_dd,
            annual_return=annual_return,
            manager=manager,
            scale=scale,
            trend=trend,
            recent_performance=recent_perf
        )
        
        # 计算总分
        total_score = sum(scores.values())
        
        # 获取基金名称
        fund_name = fund_info.get('基金简称', fund_info.get('基金名称', '未知'))
        
        return {
            'fund_code': fund_code,
            'fund_name': fund_name,
            'fund_info': fund_info,
            'indicators': {
                'sharpe_ratio': round(sharpe, 2),
                'max_drawdown': round(max_dd * 100, 2),  # 转为百分比
                'annual_return': round(annual_return * 100, 2),  # 转为百分比
                'volatility': round(volatility * 100, 2),
                'sortino_ratio': round(sortino, 2),
                'calmar_ratio': round(calmar, 2),
                'trend': trend,
                'recent_performance': round(recent_perf * 100, 2),  # 转为百分比
            },
            'scores': scores,
            'total_score': round(total_score, 1),
            'manager': manager or '未知',
            'scale': scale,
        }
    
    def _calculate_scores(
        self,
        sharpe: float,
        max_drawdown: float,
        annual_return: float,
        manager: Optional[str],
        scale: Optional[float],
        trend: str,
        recent_performance: float
    ) -> Dict[str, float]:
        """
        计算各项指标的得分（0-100分）
        """
        scores = {}
        
        # 1. 夏普比率得分 (25分)
        # 夏普比率 > 2 优秀, 1-2 良好, 0-1 一般, <0 差
        if sharpe >= 2:
            scores['sharpe'] = 25
        elif sharpe >= 1:
            scores['sharpe'] = 15 + (sharpe - 1) * 10
        elif sharpe >= 0:
            scores['sharpe'] = sharpe * 15
        else:
            scores['sharpe'] = max(0, 5 + sharpe * 5)
        
        # 2. 最大回撤得分 (20分)
        # 回撤越小越好: <10% 优秀, 10-20% 良好, 20-30% 一般, >30% 差
        if max_drawdown <= 0.10:
            scores['max_drawdown'] = 20
        elif max_drawdown <= 0.20:
            scores['max_drawdown'] = 20 - (max_drawdown - 0.10) * 100
        elif max_drawdown <= 0.30:
            scores['max_drawdown'] = 10 - (max_drawdown - 0.20) * 50
        else:
            scores['max_drawdown'] = max(0, 5 - (max_drawdown - 0.30) * 25)
        
        # 3. 年化收益得分 (20分)
        # 年化收益 > 20% 优秀, 10-20% 良好, 0-10% 一般, <0% 差
        if annual_return >= 0.20:
            scores['annual_return'] = 20
        elif annual_return >= 0.10:
            scores['annual_return'] = 15 + (annual_return - 0.10) * 50
        elif annual_return >= 0:
            scores['annual_return'] = annual_return * 150
        else:
            scores['annual_return'] = max(0, 5 + annual_return * 50)
        
        # 4. 基金经理得分 (15分)
        # 有经理信息且任职年限长得分高
        if manager and manager != '未知':
            scores['manager'] = 12  # 有经理信息基础分
        else:
            scores['manager'] = 6  # 无经理信息
        
        # 5. 基金规模得分 (10分)
        # 适中规模 5-100亿 最佳
        if scale is not None:
            if 5 <= scale <= 100:
                scores['scale'] = 10
            elif 1 <= scale < 5:
                scores['scale'] = 6
            elif 100 < scale <= 500:
                scores['scale'] = 8
            else:
                scores['scale'] = 4
        else:
            scores['scale'] = 5  # 无规模信息
        
        # 6. 近期趋势得分 (10分)
        if trend == 'up':
            scores['trend'] = 10
        elif trend == 'neutral':
            scores['trend'] = 6
        else:  # down
            scores['trend'] = 2
        
        # 加上近期表现的加成
        if recent_performance > 0.10:
            scores['trend'] = min(10, scores['trend'] + 2)
        elif recent_performance < -0.10:
            scores['trend'] = max(0, scores['trend'] - 2)
        
        return scores
    
    def get_score_level(self, score: float) -> Tuple[str, str]:
        """
        根据总分返回等级和描述
        
        Args:
            score: 总分 (0-100)
        
        Returns:
            (等级, 描述)
        """
        if score >= 85:
            return 'A+', '非常优秀，强烈推荐'
        elif score >= 75:
            return 'A', '优秀，推荐买入'
        elif score >= 65:
            return 'B+', '良好，可以持有'
        elif score >= 55:
            return 'B', '一般，谨慎持有'
        elif score >= 45:
            return 'C', '较差，建议观望'
        else:
            return 'D', '很差，建议卖出'


# 单例实例
fund_analyzer = FundAnalyzer()
