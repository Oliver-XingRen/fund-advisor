"""
投资建议引擎
根据基金分析结果给出买/卖/持有建议
"""
from typing import Dict, Optional, Tuple
from src.analyzer import fund_analyzer


class InvestmentAdvisor:
    """投资建议引擎"""
    
    def __init__(self):
        self.analyzer = fund_analyzer
    
    def get_advice(self, fund_code: str, is_held: bool = False) -> Optional[Dict]:
        """
        获取投资建议
        
        Args:
            fund_code: 基金代码
            is_held: 是否已持有
        
        Returns:
            建议结果字典
        """
        # 分析基金
        analysis = self.analyzer.analyze_fund(fund_code)
        if analysis is None:
            return None
        
        score = analysis['total_score']
        trend = analysis['indicators']['trend']
        max_dd = analysis['indicators']['max_drawdown']
        recent_perf = analysis['indicators']['recent_performance']
        
        # 生成建议
        if is_held:
            action, reason = self._get_held_advice(score, trend, max_dd, recent_perf)
        else:
            action, reason = self._get_new_advice(score, trend, max_dd, recent_perf)
        
        # 获取等级
        level, level_desc = self.analyzer.get_score_level(score)
        
        return {
            'fund_code': fund_code,
            'fund_name': analysis['fund_name'],
            'score': score,
            'level': level,
            'level_desc': level_desc,
            'action': action,
            'reason': reason,
            'indicators': analysis['indicators'],
            'is_held': is_held,
        }
    
    def _get_held_advice(self, score: float, trend: str, max_dd: float, recent_perf: float) -> Tuple[str, str]:
        """
        已持有基金的建议
        
        Returns:
            (动作, 原因)
        """
        # 卖出条件
        if score < 50:
            return '卖出', f'基金评分较低({score:.1f}分)，整体表现不佳，建议止损卖出'
        
        if score < 60 and trend == 'down':
            return '卖出', f'基金评分一般({score:.1f}分)且处于下降趋势，建议及时止损'
        
        if max_dd > 30:
            return '卖出', f'最大回撤过大({max_dd:.1f}%)，风险过高，建议卖出控制风险'
        
        if recent_perf < -15 and trend == 'down':
            return '卖出', f'近期表现差({recent_perf:.1f}%)且趋势向下，建议卖出'
        
        # 加仓条件
        if score >= 80 and trend == 'up':
            return '加仓', f'基金评分优秀({score:.1f}分)且处于上升趋势，可以适当加仓'
        
        if score >= 75 and recent_perf > 10:
            return '加仓', f'基金评分良好({score:.1f}分)且近期表现强势，可以加仓'
        
        # 持有条件
        if score >= 70:
            return '持有', f'基金评分良好({score:.1f}分)，继续持有'
        
        if score >= 60 and trend != 'down':
            return '持有', f'基金评分中等({score:.1f}分)，无明显风险，继续持有观察'
        
        # 观望条件
        return '观望', f'基金评分一般({score:.1f}分)，建议观望，谨慎操作'
    
    def _get_new_advice(self, score: float, trend: str, max_dd: float, recent_perf: float) -> Tuple[str, str]:
        """
        未持有基金的建议
        
        Returns:
            (动作, 原因)
        """
        # 强烈推荐买入
        if score >= 80 and trend == 'up':
            return '强烈推荐买入', f'基金评分优秀({score:.1f}分)，处于上升趋势，强烈推荐买入'
        
        # 推荐买入
        if score >= 75 and trend != 'down':
            return '推荐买入', f'基金评分良好({score:.1f}分)，表现稳定，推荐买入'
        
        if score >= 70 and recent_perf > 5:
            return '推荐买入', f'基金评分良好({score:.1f}分)且近期表现不错，可以买入'
        
        # 可以买入
        if score >= 65 and trend == 'up':
            return '可以买入', f'基金评分中等偏上({score:.1f}分)且趋势向上，可以考虑买入'
        
        # 观望
        if score >= 60:
            return '观望', f'基金评分中等({score:.1f}分)，建议观望，等待更好时机'
        
        # 不建议买入
        if score >= 50:
            return '不建议买入', f'基金评分一般({score:.1f}分)，不建议现在买入'
        
        # 强烈不建议
        return '强烈不建议买入', f'基金评分较低({score:.1f}分)，风险较高，强烈不建议买入'
    
    def format_advice(self, advice: Dict) -> str:
        """
        格式化建议输出
        
        Args:
            advice: 建议字典
        
        Returns:
            格式化的字符串
        """
        if advice is None:
            return "无法获取基金信息，请检查基金代码是否正确。"
        
        lines = []
        lines.append("=" * 50)
        lines.append(f"📊 基金分析报告: {advice['fund_name']} ({advice['fund_code']})")
        lines.append("=" * 50)
        
        # 评分和等级
        lines.append(f"\n📈 综合评分: {advice['score']:.1f}/100 ({advice['level']} - {advice['level_desc']})")
        
        # 关键指标
        ind = advice['indicators']
        lines.append(f"\n📋 关键指标:")
        lines.append(f"  • 夏普比率: {ind['sharpe_ratio']}")
        lines.append(f"  • 最大回撤: {ind['max_drawdown']:.1f}%")
        lines.append(f"  • 年化收益: {ind['annual_return']:.1f}%")
        lines.append(f"  • 近期表现: {ind['recent_performance']:.1f}%")
        lines.append(f"  • 趋势信号: {ind['trend']}")
        
        # 投资建议
        lines.append(f"\n💡 投资建议: 【{advice['action']}】")
        lines.append(f"📝 建议理由: {advice['reason']}")
        
        # 状态标识
        status = "已持有" if advice['is_held'] else "未持有"
        lines.append(f"\n📌 当前状态: {status}")
        
        lines.append("\n" + "=" * 50)
        lines.append("⚠️  免责声明: 以上分析仅供参考，不构成投资建议。投资有风险，决策需谨慎。")
        
        return "\n".join(lines)


# 单例实例
advisor = InvestmentAdvisor()
