"""
基金推荐模块
基于多维度指标推荐优质基金
"""
import pandas as pd
from typing import List, Dict, Optional
from src.data_fetcher import fund_fetcher
from src.analyzer import fund_analyzer
import warnings
warnings.filterwarnings('ignore')


class FundRecommender:
    """基金推荐器"""
    
    # 推荐的基金类型
    FUND_TYPES = ['股票型', '混合型', '指数型']
    
    def recommend_top_funds(self, top_n: int = 3, fund_type: str = "混合型") -> List[Dict]:
        """
        推荐Top N优质基金
        
        Args:
            top_n: 推荐数量
            fund_type: 基金类型
        
        Returns:
            推荐基金列表
        """
        print(f"\n🔍 正在搜索优质 {fund_type} 基金...")
        
        # 获取基金排行
        ranking = fund_fetcher.get_fund_ranking(fund_type=fund_type, top_n=50)
        
        if ranking is None or ranking.empty:
            print("❌ 获取基金排行失败")
            return []
        
        # 分析每只基金
        analyzed_funds = []
        total = len(ranking)
        
        for idx, row in ranking.iterrows():
            fund_code = str(row.get('基金代码', ''))
            if not fund_code:
                continue
            
            # 显示进度
            progress = len(analyzed_funds) + 1
            if progress % 10 == 0:
                print(f"  分析进度: {progress}/{total}...")
            
            # 分析基金
            analysis = fund_analyzer.analyze_fund(fund_code)
            if analysis is None:
                continue
            
            # 添加排行数据
            analysis['ranking_data'] = {
                '近1周': row.get('近1周', ''),
                '近1月': row.get('近1月', ''),
                '近3月': row.get('近3月', ''),
                '近6月': row.get('近6月', ''),
                '近1年': row.get('近1年', ''),
            }
            
            analyzed_funds.append(analysis)
        
        if not analyzed_funds:
            print("❌ 没有找到可分析的基金")
            return []
        
        # 按总分排序
        analyzed_funds.sort(key=lambda x: x['total_score'], reverse=True)
        
        # 筛选优质基金
        recommended = []
        for fund in analyzed_funds:
            # 筛选条件
            score = fund['total_score']
            trend = fund['indicators']['trend']
            max_dd = fund['indicators']['max_drawdown']
            annual_return = fund['indicators']['annual_return']
            
            # 基本筛选条件
            if score < 65:
                continue
            
            if max_dd > 25:  # 回撤不超过25%
                continue
            
            if annual_return < 5:  # 年化收益至少5%
                continue
            
            # 优先选择趋势向上的
            if trend == 'down' and score < 75:
                continue
            
            recommended.append(fund)
            
            if len(recommended) >= top_n:
                break
        
        return recommended
    
    def recommend_diversified(self, top_n: int = 3) -> List[Dict]:
        """
        推荐分散化的基金组合
        
        Args:
            top_n: 推荐数量
        
        Returns:
            推荐基金列表
        """
        print("\n🎯 正在构建分散化投资组合...")
        
        all_recommended = []
        
        # 从每种类型中选一只最优的
        for fund_type in self.FUND_TYPES:
            print(f"\n  📊 分析 {fund_type} 基金...")
            type_recommended = self.recommend_top_funds(top_n=1, fund_type=fund_type)
            if type_recommended:
                all_recommended.extend(type_recommended)
        
        # 如果不够，从混合型中补充
        if len(all_recommended) < top_n:
            print("\n  📊 补充更多混合型基金...")
            more = self.recommend_top_funds(top_n=top_n - len(all_recommended), fund_type="混合型")
            # 排除已推荐的
            existing_codes = {f['fund_code'] for f in all_recommended}
            for fund in more:
                if fund['fund_code'] not in existing_codes:
                    all_recommended.append(fund)
                    if len(all_recommended) >= top_n:
                        break
        
        return all_recommended[:top_n]
    
    def format_recommendations(self, recommendations: List[Dict]) -> str:
        """
        格式化推荐结果
        
        Args:
            recommendations: 推荐基金列表
        
        Returns:
            格式化的字符串
        """
        if not recommendations:
            return "❌ 暂无推荐基金"
        
        lines = []
        lines.append("=" * 50)
        lines.append("🌟 优质基金推荐")
        lines.append("=" * 50)
        
        for i, fund in enumerate(recommendations, 1):
            lines.append(f"\n{'─' * 50}")
            lines.append(f"🏆 推荐 #{i}: {fund['fund_name']} ({fund['fund_code']})")
            lines.append(f"{'─' * 50}")
            
            # 评分
            level, level_desc = fund_analyzer.get_score_level(fund['total_score'])
            lines.append(f"  📈 综合评分: {fund['total_score']:.1f}/100 ({level})")
            lines.append(f"  📊 等级评价: {level_desc}")
            
            # 关键指标
            ind = fund['indicators']
            lines.append(f"\n  📋 关键指标:")
            lines.append(f"    • 夏普比率: {ind['sharpe_ratio']}")
            lines.append(f"    • 最大回撤: {ind['max_drawdown']:.1f}%")
            lines.append(f"    • 年化收益: {ind['annual_return']:.1f}%")
            lines.append(f"    • 近期表现: {ind['recent_performance']:.1f}%")
            lines.append(f"    • 趋势信号: {ind['trend']}")
            
            # 排行数据
            if 'ranking_data' in fund:
                rank = fund['ranking_data']
                lines.append(f"\n  📅 历史表现:")
                for period, value in rank.items():
                    if value:
                        lines.append(f"    • {period}: {value}%")
            
            # 建议
            if fund['total_score'] >= 75:
                lines.append(f"\n  💡 建议: ✅ 推荐买入")
            elif fund['total_score'] >= 65:
                lines.append(f"\n  💡 建议: ⚠️ 可以关注")
            else:
                lines.append(f"\n  💡 建议: 📋 仅供观察")
        
        lines.append("\n" + "=" * 50)
        lines.append("📝 投资建议:")
        lines.append("  1. 建议分散投资，不要把所有资金放在一只基金")
        lines.append("  2. 定期定额投资，降低择时风险")
        lines.append("  3. 长期持有，避免频繁交易")
        lines.append("  4. 根据自身风险承受能力选择基金")
        lines.append("\n⚠️  免责声明: 以上推荐仅供参考，不构成投资建议。")
        
        return "\n".join(lines)


# 单例实例
fund_recommender = FundRecommender()
