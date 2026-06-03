"""
数据获取模块
使用 AkShare 获取基金数据
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')


class FundDataFetcher:
    """基金数据获取器"""
    
    def __init__(self):
        self.cache = {}  # 简单缓存
    
    def get_fund_nav(self, fund_code: str, days: int = 365) -> Optional[pd.DataFrame]:
        """
        获取基金净值数据
        
        Args:
            fund_code: 基金代码
            days: 获取天数
        
        Returns:
            DataFrame with columns: [date, nav, acc_nav]
        """
        cache_key = f"nav_{fund_code}_{days}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # 使用东方财富接口获取基金净值
            df = ak.fund_open_fund_info_em(symbol=fund_code, indicator="单位净值走势")
            
            if df is None or df.empty:
                return None
            
            # 统一列名
            df.columns = ['date', 'nav', 'acc_nav', 'daily_return']
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date').reset_index(drop=True)
            
            # 只保留最近N天
            if days and len(df) > days:
                df = df.tail(days).reset_index(drop=True)
            
            # 确保数值类型
            df['nav'] = pd.to_numeric(df['nav'], errors='coerce')
            df = df.dropna(subset=['nav'])
            
            self.cache[cache_key] = df
            return df
            
        except Exception as e:
            print(f"获取基金 {fund_code} 净值失败: {e}")
            return None
    
    def get_fund_info(self, fund_code: str) -> Optional[Dict]:
        """
        获取基金基本信息
        
        Args:
            fund_code: 基金代码
        
        Returns:
            基金信息字典
        """
        cache_key = f"info_{fund_code}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # 获取基金基本信息
            df = ak.fund_open_fund_info_em(symbol=fund_code, indicator="基金概况")
            
            if df is None or df.empty:
                # 尝试从另一个接口获取
                return self._get_fund_basic_info(fund_code)
            
            info = {}
            for _, row in df.iterrows():
                key = row.iloc[0] if len(row) > 0 else ""
                value = row.iloc[1] if len(row) > 1 else ""
                info[str(key)] = str(value)
            
            self.cache[cache_key] = info
            return info
            
        except Exception as e:
            print(f"获取基金 {fund_code} 信息失败: {e}")
            return self._get_fund_basic_info(fund_code)
    
    def _get_fund_basic_info(self, fund_code: str) -> Optional[Dict]:
        """从基金排行接口获取基本信息"""
        try:
            # 获取基金排行数据
            df = ak.fund_open_fund_rank_em(symbol="全部")
            
            if df is None or df.empty:
                return None
            
            # 查找对应基金
            fund_row = df[df['基金代码'] == fund_code]
            
            if fund_row.empty:
                return None
            
            row = fund_row.iloc[0]
            info = {
                '基金代码': str(row.get('基金代码', '')),
                '基金简称': str(row.get('基金简称', '')),
                '单位净值': str(row.get('单位净值', '')),
                '累计净值': str(row.get('累计净值', '')),
                '日增长率': str(row.get('日增长率', '')),
                '近1周': str(row.get('近1周', '')),
                '近1月': str(row.get('近1月', '')),
                '近3月': str(row.get('近3月', '')),
                '近6月': str(row.get('近6月', '')),
                '近1年': str(row.get('近1年', '')),
                '今年来': str(row.get('今年来', '')),
            }
            
            self.cache[f"info_{fund_code}"] = info
            return info
            
        except Exception as e:
            print(f"获取基金 {fund_code} 基本信息失败: {e}")
            return None
    
    def get_fund_ranking(self, fund_type: str = "全部", top_n: int = 100) -> Optional[pd.DataFrame]:
        """
        获取基金排行
        
        Args:
            fund_type: 基金类型 (全部, 股票型, 混合型, 债券型, 指数型)
            top_n: 获取数量
        
        Returns:
            基金排行DataFrame
        """
        try:
            df = ak.fund_open_fund_rank_em(symbol=fund_type)
            
            if df is None or df.empty:
                return None
            
            # 只保留前N个
            return df.head(top_n)
            
        except Exception as e:
            print(f"获取基金排行失败: {e}")
            return None
    
    def get_fund_manager(self, fund_code: str) -> Optional[str]:
        """
        获取基金经理信息
        
        Args:
            fund_code: 基金代码
        
        Returns:
            基金经理姓名
        """
        try:
            info = self.get_fund_info(fund_code)
            if info and '基金经理' in info:
                return info['基金经理']
            return None
        except:
            return None
    
    def get_fund_scale(self, fund_code: str) -> Optional[float]:
        """
        获取基金规模（亿元）
        
        Args:
            fund_code: 基金代码
        
        Returns:
            基金规模
        """
        try:
            info = self.get_fund_info(fund_code)
            if info and '资产规模' in info:
                scale_str = info['资产规模']
                # 解析规模字符串，如 "123.45亿元"
                import re
                match = re.search(r'([\d.]+)', scale_str)
                if match:
                    return float(match.group(1))
            return None
        except:
            return None


# 单例实例
fund_fetcher = FundDataFetcher()
