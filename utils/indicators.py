"""
技术指标计算工具模块
计算夏普比率、最大回撤、年化收益率等关键指标
"""
import numpy as np
import pandas as pd
from typing import Optional


def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.03, periods: int = 252) -> float:
    """
    计算夏普比率
    
    Args:
        returns: 日收益率序列
        risk_free_rate: 无风险利率，默认3%
        periods: 年化周期，默认252个交易日
    
    Returns:
        夏普比率
    """
    if returns.empty or len(returns) < 2:
        return 0.0
    
    excess_returns = returns - risk_free_rate / periods
    if excess_returns.std() == 0:
        return 0.0
    
    return np.sqrt(periods) * excess_returns.mean() / excess_returns.std()


def calculate_max_drawdown(nav_series: pd.Series) -> float:
    """
    计算最大回撤
    
    Args:
        nav_series: 净值序列
    
    Returns:
        最大回撤（正数，如0.15表示15%回撤）
    """
    if nav_series.empty or len(nav_series) < 2:
        return 0.0
    
    cummax = nav_series.cummax()
    drawdown = (nav_series - cummax) / cummax
    return abs(drawdown.min())


def calculate_annualized_return(nav_series: pd.Series, periods: int = 252) -> float:
    """
    计算年化收益率
    
    Args:
        nav_series: 净值序列
        periods: 年化周期，默认252个交易日
    
    Returns:
        年化收益率
    """
    if nav_series.empty or len(nav_series) < 2:
        return 0.0
    
    total_return = nav_series.iloc[-1] / nav_series.iloc[0] - 1
    days = len(nav_series)
    years = days / periods
    
    if years <= 0:
        return 0.0
    
    return (1 + total_return) ** (1 / years) - 1


def calculate_volatility(returns: pd.Series, periods: int = 252) -> float:
    """
    计算年化波动率
    
    Args:
        returns: 日收益率序列
        periods: 年化周期
    
    Returns:
        年化波动率
    """
    if returns.empty:
        return 0.0
    
    return returns.std() * np.sqrt(periods)


def calculate_sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.03, periods: int = 252) -> float:
    """
    计算索提诺比率（只考虑下行风险）
    
    Args:
        returns: 日收益率序列
        risk_free_rate: 无风险利率
        periods: 年化周期
    
    Returns:
        索提诺比率
    """
    if returns.empty or len(returns) < 2:
        return 0.0
    
    excess_returns = returns - risk_free_rate / periods
    downside_returns = excess_returns[excess_returns < 0]
    
    if len(downside_returns) == 0 or downside_returns.std() == 0:
        return 0.0
    
    return np.sqrt(periods) * excess_returns.mean() / downside_returns.std()


def calculate_calmar_ratio(nav_series: pd.Series, periods: int = 252) -> float:
    """
    计算卡尔玛比率（年化收益/最大回撤）
    
    Args:
        nav_series: 净值序列
        periods: 年化周期
    
    Returns:
        卡尔玛比率
    """
    annual_return = calculate_annualized_return(nav_series, periods)
    max_dd = calculate_max_drawdown(nav_series)
    
    if max_dd == 0:
        return 0.0
    
    return annual_return / max_dd


def get_trend_signal(nav_series: pd.Series, short_window: int = 20, long_window: int = 60) -> str:
    """
    获取趋势信号（基于均线）
    
    Args:
        nav_series: 净值序列
        short_window: 短期均线窗口
        long_window: 长期均线窗口
    
    Returns:
        'up' 上升趋势, 'down' 下降趋势, 'neutral' 震荡
    """
    if len(nav_series) < long_window:
        return 'neutral'
    
    short_ma = nav_series.rolling(window=short_window).mean().iloc[-1]
    long_ma = nav_series.rolling(window=long_window).mean().iloc[-1]
    
    if short_ma > long_ma * 1.02:
        return 'up'
    elif short_ma < long_ma * 0.98:
        return 'down'
    else:
        return 'neutral'


def calculate_recent_performance(nav_series: pd.Series, days: int = 90) -> float:
    """
    计算近期表现（最近N天的收益率）
    
    Args:
        nav_series: 净值序列
        days: 天数
    
    Returns:
        近期收益率
    """
    if len(nav_series) < days:
        return 0.0
    
    return nav_series.iloc[-1] / nav_series.iloc[-days] - 1
