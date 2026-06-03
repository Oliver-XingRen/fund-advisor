#!/usr/bin/env python3
"""
基金智能投资顾问 - 主程序入口
功能：基金分析、投资建议、基金推荐
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.advisor import advisor
from src.recommender import fund_recommender


def print_banner():
    """打印程序横幅"""
    print("\n" + "=" * 50)
    print("📊 基金智能投资顾问 v1.0")
    print("=" * 50)
    print("💡 功能：基金分析 | 投资建议 | 优质推荐")
    print("⚠️  免责声明：仅供学习参考，不构成投资建议")
    print("=" * 50)


def print_menu():
    """打印菜单"""
    print("\n📋 请选择操作：")
    print("  1. 分析我持有的基金")
    print("  2. 评估新基金（未持有）")
    print("  3. 推荐优质基金")
    print("  4. 退出")
    print()


def analyze_held_fund():
    """分析持有的基金"""
    fund_code = input("请输入持有的基金代码: ").strip()
    
    if not fund_code:
        print("❌ 基金代码不能为空")
        return
    
    print(f"\n🔍 正在分析基金 {fund_code}...")
    advice = advisor.get_advice(fund_code, is_held=True)
    print(advisor.format_advice(advice))


def evaluate_new_fund():
    """评估新基金"""
    fund_code = input("请输入要评估的基金代码: ").strip()
    
    if not fund_code:
        print("❌ 基金代码不能为空")
        return
    
    print(f"\n🔍 正在评估基金 {fund_code}...")
    advice = advisor.get_advice(fund_code, is_held=False)
    print(advisor.format_advice(advice))


def recommend_funds():
    """推荐优质基金"""
    print("\n📊 推荐模式：")
    print("  1. 推荐混合型基金（稳健）")
    print("  2. 推荐股票型基金（激进）")
    print("  3. 推荐指数型基金（被动）")
    print("  4. 分散化组合推荐")
    
    choice = input("\n请选择 [1/2/3/4]: ").strip()
    
    type_map = {
        '1': '混合型',
        '2': '股票型',
        '3': '指数型',
    }
    
    if choice in type_map:
        fund_type = type_map[choice]
        recommendations = fund_recommender.recommend_top_funds(top_n=3, fund_type=fund_type)
    elif choice == '4':
        recommendations = fund_recommender.recommend_diversified(top_n=3)
    else:
        print("❌ 无效选择")
        return
    
    print(fund_recommender.format_recommendations(recommendations))


def main():
    """主函数"""
    print_banner()
    
    while True:
        print_menu()
        choice = input("请选择操作 [1/2/3/4]: ").strip()
        
        if choice == '1':
            analyze_held_fund()
        elif choice == '2':
            evaluate_new_fund()
        elif choice == '3':
            recommend_funds()
        elif choice == '4':
            print("\n👋 感谢使用，再见！")
            break
        else:
            print("❌ 无效选择，请重新输入")
        
        input("\n按回车键继续...")


if __name__ == "__main__":
    main()
