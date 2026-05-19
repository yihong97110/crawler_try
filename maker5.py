"""
修复版慢慢买爬虫 - 针对新页面结构
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
import time
import os


def crawl_manmanbuy_fixed(keyword="iphone", max_items=20):
    """
    修复版爬虫 - 适配新的慢慢买页面结构
    
    新页面结构使用 DiscountItemPC_box__m9G3M 作为商品容器
    """
    
    print("=" * 70)
    print("修复版慢慢买爬虫")
    print("=" * 70)
    
    # 第1步: 构建URL
    encoded_keyword = requests.utils.quote(keyword)
    url = f"https://s.manmanbuy.com/Default.aspx?key={encoded_keyword}"
    
    print(f"\n📌 搜索: {keyword}")
    print(f"🔗 URL: {url}")
    
    # 第2步: 请求页面
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Referer': 'https://www.manmanbuy.com/',
    }
    
    print(f"\n📌 正在请求页面...")
    response = requests.get(url, headers=headers, timeout=20)
    print(f"✓ 状态码: {response.status_code}")
    print(f"✓ 页面大小: {len(response.text)} 字节")
    
    # 保存HTML
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    html_file = f'crawler_output/page_fixed_{keyword}_{timestamp}.html'
    os.makedirs('crawler_output', exist_ok=True)
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(response.text)
    print(f"✓ HTML已保存: {html_file}")
    
    # 第3步: 解析HTML
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 第4步: 定位商品容器（使用新的选择器）
    print(f"\n📌 定位商品容器...")
    
    # 新页面结构使用的选择器
    new_selectors = [
        'div.DiscountItemPC_box__m9G3M',  # 主容器
        'div.DiscountItemPC_discountItem__btTF1',  # 商品项
        'div.SiderNewDiscountPC_item__udk_K',  # 侧边栏商品
    ]
    
    product_containers = []
    used_selector = None
    
    for selector in new_selectors:
        containers = soup.select(selector)
        if containers:
            product_containers.extend(containers)
            used_selector = selector
            print(f"✓ 使用选择器: {selector}")
            print(f"✓ 找到 {len(containers)} 个商品容器")
            break
    
    # 如果新选择器找不到，尝试备用方法
    if not product_containers:
        print("✗ 新选择器未找到，使用备用方法...")
        # 查找所有包含价格和链接的div
        price_pattern = r'\b\d{3,5}(?:\.\d{2})?\b'
        for div in soup.find_all('div'):
            text = div.get_text(strip=True)
            has_price = re.search(price_pattern, text)
            has_link = div.find('a', href=True) is not None
            has_title = 20 < len(text) < 300
            if has_price and has_link and has_title:
                product_containers.append(div)
        
        print(f"✓ 备用方法找到 {len(product_containers)} 个商品容器")
    
    # 限制数量
    product_containers = product_containers[:max_items]
    print(f"✓ 将处理 {len(product_containers)} 个商品")
    
    # 第5步: 提取商品信息
    print(f"\n📌 提取商品信息...")
    
    products_list = []
    
    for i, container in enumerate(product_containers, 1):
        try:
            product = extract_product_v2(container)
            if product and product.get('title') and product.get('current_price'):
                # 转换价格
                try:
                    price_float = float(product['current_price'])
                    product['price_float'] = price_float
                except:
                    product['price_float'] = 0
                    continue
                
                products_list.append(product)
                print(f"[{i}/{len(product_containers)}] ✓ {product['title'][:35]}... - ¥{product['current_price']}")
            else:
                print(f"[{i}/{len(product_containers)}] ✗ 提取失败")
                
        except Exception as e:
            print(f"[{i}/{len(product_containers)}] ✗ 异常: {e}")
            continue
    
    print(f"\n✓ 成功提取 {len(products_list)} 个商品")
    
    if not products_list:
        print("\n⚠️ 未能提取到商品，可能需要调整提取逻辑")
        return None
    
    # 第6步: 价格分析
    products_list.sort(key=lambda x: x.get('price_float', 0))
    prices = [p['price_float'] for p in products_list]
    
    price_analysis = {
        'min_price': min(prices),
        'max_price': max(prices),
        'avg_price': sum(prices) / len(prices),
        'price_range': max(prices) - min(prices),
        'cheapest_product': products_list[0],
        'most_expensive_product': products_list[-1],
        'total_products': len(products_list)
    }
    
    print(f"\n📊 价格分析:")
    print(f"  最低价: ¥{price_analysis['min_price']:.2f}")
    print(f"  最高价: ¥{price_analysis['max_price']:.2f}")
    print(f"  平均价: ¥{price_analysis['avg_price']:.2f}")
    
    # 第7步: 保存结果
    result = {
        'keyword': keyword,
        'products': products_list,
        'price_analysis': price_analysis,
        'total_count': len(products_list),
        'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'source_url': url
    }
    
    # 保存JSON
    json_file = f'crawler_output/products_fixed_{keyword}_{timestamp}.json'
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n✓ JSON已保存: {json_file}")
    
    # 保存CSV
    csv_file = f'crawler_output/products_fixed_{keyword}_{timestamp}.csv'
    with open(csv_file, 'w', newline='', encoding='utf-8-sig') as f:
        import csv
        fieldnames = ['序号', '标题', '价格', '平台', '时间', '链接']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for i, p in enumerate(products_list, 1):
            writer.writerow({
                '序号': i,
                '标题': p.get('title', ''),
                '价格': p.get('current_price', ''),
                '平台': p.get('platform', ''),
                '时间': p.get('time', ''),
                '链接': p.get('link', '')
            })
    print(f"✓ CSV已保存: {csv_file}")
    
    return result


def extract_product_v2(container):
    """
    提取商品信息 - 适配新页面结构
    
    新页面结构:
    <div class="DiscountItemPC_box__m9G3M">
        <div class="DiscountItemPC_itemContent__TuAo6">
            <div class="DiscountItemPC_itemTitle__hlI5m">标题</div>
            <div class="DiscountItemPC_itemSubTitle__rWgWK">副标题</div>
            <div class="DiscountItemPC_itemMeta__AKymb">
                <div class="DiscountItemPC_itemMetaLeft__1uu7l">
                    <span class="DiscountItemPC_iconHot__u6Zqq">热度</span>
                    <span class="DiscountItemPC_iconComment__nkMYa">评论</span>
                </div>
                <div class="DiscountItemPC_itemMetaRight__WksrO">
                    <span class="DiscountItemPC_itemTime__F_Ku_">时间</span>
                    <span class="DiscountItemPC_itemMall__R8PlE">平台</span>
                </div>
            </div>
        </div>
    </div>
    """
    product = {}
    
    # 1. 提取标题
    title_elem = container.select_one('.DiscountItemPC_itemTitle__hlI5m')
    if title_elem:
        title = title_elem.get_text(strip=True)
        # 移除"精选"前缀
        title = title.replace('精选', '')
        product['title'] = title
    else:
        # 备用方法：从a标签获取
        link_elem = container.find('a')
        if link_elem:
            title = link_elem.get('title') or link_elem.get_text(strip=True)
            product['title'] = title if len(title) > 5 else None
    
    if not product.get('title'):
        return None
    
    # 2. 提取副标题
    subtitle_elem = container.select_one('.DiscountItemPC_itemSubTitle__rWgWK')
    if subtitle_elem:
        subtitle = subtitle_elem.get_text(strip=True)
        product['subtitle'] = subtitle
    
    # 3. 提取价格（从文本中提取）
    text = container.get_text()
    # 匹配价格模式：3-5位数字
    price_match = re.search(r'(\d{3,5})(?:元|\.?0{0,2})', text)
    if price_match:
        product['current_price'] = price_match.group(1)
    else:
        # 备用：查找任何3-5位数字
        price_match = re.search(r'\b(\d{3,5})\b', text)
        if price_match:
            # 验证是否合理价格（50-10000）
            try:
                price = float(price_match.group(1))
                if 50 <= price <= 10000:
                    product['current_price'] = str(price)
                else:
                    return None
            except:
                return None
        else:
            return None
    
    # 4. 提取平台
    platform_elem = container.select_one('.DiscountItemPC_itemMall__R8PlE')
    if platform_elem:
        product['platform'] = platform_elem.get_text(strip=True)
    else:
        # 从文本中识别平台
        platform_patterns = {
            '京东': ['京东', 'jd', 'JD'],
            '天猫': ['天猫', 'tmall', 'TMALL'],
            '淘宝': ['淘宝', 'taobao', 'TB'],
            '拼多多': ['拼多多', 'pinduoduo', 'PDD'],
            '苏宁': ['苏宁', 'suning', 'SN'],
            '唯品会': ['唯品会', 'vip', 'VIP'],
        }
        text = container.get_text()
        for platform_name, patterns in platform_patterns.items():
            if any(re.search(p, text, re.I) for p in patterns):
                product['platform'] = platform_name
                break
        else:
            product['platform'] = '未知平台'
    
    # 5. 提取时间
    time_elem = container.select_one('.DiscountItemPC_itemTime__F_Ku_')
    if time_elem:
        product['time'] = time_elem.get_text(strip=True)
    else:
        product['time'] = ''
    
    # 6. 提取热度
    hot_elem = container.select_one('.DiscountItemPC_iconHot__u6Zqq')
    if hot_elem:
        product['hot'] = hot_elem.get_text(strip=True)
    
    # 7. 提取评论数
    comment_elem = container.select_one('.DiscountItemPC_iconComment__nkMYa')
    if comment_elem:
        product['comments'] = comment_elem.get_text(strip=True)
    
    # 8. 提取链接
    link_elem = container.find('a', href=True)
    if link_elem:
        href = link_elem['href']
        if href.startswith('http'):
            product['link'] = href
        elif href.startswith('//'):
            product['link'] = 'https:' + href
        elif href.startswith('/'):
            product['link'] = 'https://www.manmanbuy.com' + href
        else:
            product['link'] = href
    else:
        product['link'] = ''
    
    return product


def print_result(result):
    """打印结果摘要"""
    if not result:
        print("\n❌ 没有可显示的结果")
        return
    
    print("\n" + "=" * 70)
    print("📊 爬取结果")
    print("=" * 70)
    
    print(f"\n关键词: {result['keyword']}")
    print(f"商品数量: {result['total_count']}")
    
    analysis = result['price_analysis']
    print(f"\n价格统计:")
    print(f"  最低: ¥{analysis['min_price']:.2f}")
    print(f"  最高: ¥{analysis['max_price']:.2f}")
    print(f"  平均: ¥{analysis['avg_price']:.2f}")
    
    print(f"\n最优惠商品:")
    cheapest = analysis['cheapest_product']
    print(f"  {cheapest['title'][:50]}")
    print(f"  价格: ¥{cheapest['current_price']}")
    print(f"  平台: {cheapest['platform']}")
    if cheapest.get('link'):
        print(f"  链接: {cheapest['link']}")
    
    print(f"\n商品列表:")
    for i, p in enumerate(result['products'][:10], 1):
        print(f"\n{i}. {p['title'][:45]}")
        print(f"   价格: ¥{p['current_price']} | 平台: {p['platform']}")
        if p.get('time'):
            print(f"   时间: {p['time']}")
    
    if len(result['products']) > 10:
        print(f"\n... 还有 {len(result['products']) - 10} 个商品")


def main():
    """主函数"""
    print("=" * 70)
    print("修复版慢慢买爬虫")
    print("=" * 70)
    
    keyword = input("\n请输入搜索关键词（按Enter使用默认值: iphone）: ").strip()
    if not keyword:
        keyword = "iphone"
    
    count_input = input("请输入要爬取的商品数量（按Enter使用默认值: 20）: ").strip()
    max_items = int(count_input) if count_input.isdigit() else 20
    
    result = crawl_manmanbuy_fixed(keyword, max_items)
    
    if result:
        print_result(result)
        print("\n✅ 爬取完成！")
    else:
        print("\n❌ 爬取失败")


if __name__ == "__main__":
    main()
