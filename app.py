import streamlit as st
from PIL import Image
import io
import base64
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
import textwrap
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import random
from datetime import datetime, timedelta
from reportlab.lib.utils import ImageReader
import zipfile
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
import sys
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

# 设置编码为UTF-8
if sys.version_info[0] < 3:
    reload(sys)
    sys.setdefaultencoding('utf-8')

# 注册支持中文的字体
try:
    pdfmetrics.registerFont(TTFont('SimSun', 'simsun.ttc'))
    pdfmetrics.registerFont(TTFont('SimHei', 'simhei.ttf'))
    pdfmetrics.registerFont(TTFont('Microsoft YaHei', 'msyh.ttc'))
except:
    # 如果字体不可用，使用默认字体
    pass

# 注册内置的CID CJK字体作为回退（无需提供ttf/ttc文件）
try:
    pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))  # 中文
    pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))  # 日文
except:
    pass

def _pick_cjk_font(use_bold=False, language='mandarin'):
    """选择可用的CJK字体（优先本地TTF，其次CID字体，最后Helvetica）。"""
    registered = set(pdfmetrics.getRegisteredFontNames())
    candidates = []
    if language == 'mandarin':
        candidates = ['SimHei' if use_bold else 'SimSun', 'STSong-Light']
    elif language == 'japanese':
        candidates = ['HeiseiKakuGo-W5']
    else:
        candidates = ['Helvetica-Bold' if use_bold else 'Helvetica']
    for name in candidates:
        if name in registered:
            return name
    return 'Helvetica-Bold' if use_bold else 'Helvetica'

CASHIERS = [
    # Mandarin
    "小丽", "小红", "小芳", "小华", "小美", "小玲", "小燕", "小萍", "小梅", "小兰", "小霞", "小英",
    "小丽", "小红", "小芳", "小华", "小美", "小玲", "小燕", "小萍", "小梅", "小兰", "小霞", "小英",
    "小丽", "小红", "小芳", "小华", "小美", "小玲", "小燕", "小萍", "小梅", "小兰", "小霞", "小英"
]

# 商品分类：70% 上衣，30% 裤子
SHIRTS_TOPS = [
    # Mandarin
    "男士黑色T恤", "男士白色T恤", "男士灰色T恤", "男士蓝色T恤",
    "男士红色T恤", "男士绿色T恤", "男士黄色T恤", "男士橙色T恤",
    "女士黑色T恤", "女士白色T恤", "女士灰色T恤", "女士蓝色T恤",
    "女士红色T恤", "女士绿色T恤", "女士黄色T恤", "女士粉色T恤",
    "男士条纹黑色T恤", "男士条纹白色T恤", "男士条纹蓝色T恤", "男士条纹红色T恤",
    "女士条纹黑色T恤", "女士条纹白色T恤", "女士条纹蓝色T恤", "女士条纹粉色T恤",
    "男士纯色黑色T恤", "男士纯色白色T恤", "男士纯色灰色T恤", "男士纯色蓝色T恤",
    "女士纯色黑色T恤", "女士纯色白色T恤", "女士纯色灰色T恤", "女士纯色蓝色T恤",
    "男士短袖T恤", "男士长袖T恤", "女士短袖T恤", "女士长袖T恤",
    "男士V领T恤", "男士圆领T恤", "女士V领T恤", "女士圆领T恤",
    "男士圆领T恤", "男士高领T恤", "女士圆领T恤", "女士高领T恤",
    "男士黑色衬衫", "男士白色衬衫", "男士灰色衬衫", "男士蓝色衬衫",
    "女士黑色衬衫", "女士白色衬衫", "女士灰色衬衫", "女士蓝色衬衫",
    "男士红色衬衫", "男士绿色衬衫", "男士黄色衬衫", "男士橙色衬衫",
    "女士红色衬衫", "女士绿色衬衫", "女士黄色衬衫", "女士粉色衬衫"
]

PANTS_BOTTOMS = [
    # Mandarin
    "男士黑色牛仔裤", "男士蓝色牛仔裤", "男士灰色牛仔裤", "男士白色牛仔裤",
    "女士黑色牛仔裤", "女士蓝色牛仔裤", "女士灰色牛仔裤", "女士白色牛仔裤",
    "男士黑色运动裤", "男士灰色运动裤", "男士蓝色运动裤", "男士红色运动裤",
    "女士黑色运动裤", "女士灰色运动裤", "女士蓝色运动裤", "女士粉色运动裤",
    "男士黑色短裤", "男士灰色短裤", "男士蓝色短裤", "男士红色短裤",
    "女士黑色短裤", "女士灰色短裤", "女士蓝色短裤", "女士粉色短裤",
    "男士黑色慢跑裤", "男士灰色慢跑裤", "男士蓝色慢跑裤", "男士红色慢跑裤",
    "女士黑色慢跑裤", "女士灰色慢跑裤", "女士蓝色慢跑裤", "女士粉色慢跑裤",
    "男士黑色卡其裤", "男士灰色卡其裤", "男士蓝色卡其裤", "男士棕色卡其裤",
    "女士黑色卡其裤", "女士灰色卡其裤", "女士蓝色卡其裤", "女士棕色卡其裤",
    "男士黑色休闲裤", "男士灰色休闲裤", "男士蓝色休闲裤", "男士红色休闲裤",
    "女士黑色休闲裤", "女士灰色休闲裤", "女士蓝色休闲裤", "女士粉色休闲裤",
    "男士黑色工装裤", "男士灰色工装裤", "男士蓝色工装裤", "男士红色工装裤",
    "女士黑色工装裤", "女士灰色工装裤", "女士蓝色工装裤", "女士粉色工装裤"
]

# 90个二手服装店地址（全部中文）
STORE_ADDRESSES = [
    # Mandarin - Famous Chinese Second-hand Clothing Store Addresses
    "北京市朝阳区三里屯路15号闲鱼二手服装店",
    "上海市黄浦区南京路45号转转古着店",
    "广州市天河区珠江路12号58同城二手服装",
    "深圳市福田区华强北路78号赶集网二手时尚",
    "杭州市西湖区文三路23号百姓网古着角落",
    "成都市锦江区春熙路56号淘宝二手服装商场",
    "武汉市江汉区中山大道34号京东二手风格店",
    "西安市雁塔区小寨路67号拼多多古着精品店",
    "南京市鼓楼区中山路89号唯品会二手服装中心",
    "重庆市渝中区解放碑45号小红书二手潮流店",
    "天津市和平区滨江道23号抖音古着画廊",
    "青岛市市南区香港中路78号快手二手服装角落",
    "大连市中山区人民路12号微博二手精品店",
    "厦门市思明区中山路56号微信古着商场",
    "苏州市姑苏区观前街34号QQ二手服装风格店",
    "无锡市梁溪区中山路67号阿里巴巴二手中心",
    "宁波市海曙区中山东路89号腾讯古着中心",
    "佛山市禅城区祖庙路23号百度二手服装精品店",
    "东莞市莞城区东城路45号网易二手画廊",
    "中山市石岐区孙文路78号搜狐古着中心",
    "珠海市香洲区情侣路12号新浪二手服装潮流店",
    "惠州市惠城区南坛路34号凤凰网二手商场",
    "江门市蓬江区建设路67号今日头条古着时尚店",
    "肇庆市端州区天宁路89号知乎二手服装中心",
    "清远市清城区北江路23号豆瓣二手角落",
    "韶关市浈江区风度路45号天涯古着风格店",
    "河源市源城区建设路78号猫扑二手服装中心",
    "梅州市梅江区江南路12号西祠胡同二手精品店",
    "揭阳市榕城区进贤路34号水木清华古着画廊",
    "汕头市金平区中山路67号北大未名二手服装商场",
    "潮州市湘桥区西街89号清华水木二手服装精品店",
    "汕尾市城区通航路23号复旦古着时尚店",
    "阳江市江城区漠江路45号交大二手服装中心",
    "茂名市茂南区油城路78号同济二手服装店",
    "湛江市赤坎区中山路12号华科古着店",
    "北京市海淀区中关村大街1号武大二手服装中心",
    "上海市浦东新区陆家嘴金融区2号中大二手时尚店",
    "广州市越秀区北京路步行街3号厦大古着角落",
    "深圳市南山区科技园4号川大二手服装商场",
    "杭州市滨江区江南大道5号重大二手风格店",
    "成都市高新区天府大道6号南开古着精品店",
    "武汉市洪山区光谷广场7号天大二手服装中心",
    "西安市新城区解放路8号北航二手潮流店",
    "南京市建邺区奥体大街9号北理工古着画廊",
    "重庆市江北区观音桥步行街10号北邮二手服装角落",
    "天津市河西区友谊路11号北科大二手精品店",
    "青岛市崂山区海尔路12号北化工古着商场",
    "大连市沙河口区星海广场13号北林大二手服装风格店",
    "厦门市湖里区SM城市广场14号北农大二手中心",
    "苏州市工业园区星港街15号北中医古着中心",
    "无锡市滨湖区太湖新城16号北外二手服装精品店",
    "宁波市鄞州区万达广场17号北语二手画廊",
    "佛山市南海区千灯湖18号北二外古着中心",
    "东莞市松山湖科技产业园区19号北体大二手服装潮流店",
    "中山市火炬开发区20号北音二手商场",
    "珠海市横琴新区21号中戏古着时尚店",
    "惠州市大亚湾区22号中传二手服装中心",
    "江门市蓬江区万达广场23号中音二手角落",
    "肇庆市端州区星湖广场24号中舞古着风格店",
    "清远市清城区万达广场25号中戏二手服装中心",
    "韶关市浈江区风度名城26号闲鱼二手服装精品店",
    "河源市源城区万隆城27号转转古着时尚店",
    "梅州市梅江区客都汇28号58同城二手服装中心",
    "揭阳市榕城区万达广场29号赶集网二手服装店",
    "汕头市金平区苏宁广场30号百姓网古着店",
    "潮州市湘桥区万达广场31号淘宝二手服装中心",
    "汕尾市城区信利广场32号京东二手时尚店",
    "阳江市江城区新达城33号拼多多古着角落",
    "茂名市茂南区东汇城34号唯品会二手服装商场",
    "湛江市赤坎区万达广场35号小红书二手风格店",
    "北京市西城区西单商业街36号抖音古着精品店",
    "上海市静安区南京西路37号快手二手服装中心",
    "广州市荔湾区上下九步行街38号微博二手潮流店",
    "深圳市罗湖区东门步行街39号微信古着画廊",
    "杭州市上城区湖滨银泰40号QQ二手服装角落",
    "成都市武侯区春熙路41号阿里巴巴二手精品店",
    "武汉市江岸区江汉路42号腾讯古着商场",
    "西安市碑林区钟楼43号百度二手服装风格店",
    "南京市玄武区新街口44号网易二手中心",
    "重庆市渝中区解放碑45号搜狐古着画廊",
    "天津市南开区古文化街46号新浪二手服装中心",
    "青岛市市北区台东步行街47号凤凰网古着角落",
    "大连市西岗区青泥洼桥48号今日头条二手服装商场",
    "厦门市思明区中山路49号知乎二手风格店",
    "苏州市姑苏区观前街50号豆瓣古着精品店",
    "无锡市梁溪区中山路51号天涯二手服装中心",
    "宁波市海曙区天一广场52号猫扑古着画廊",
    "佛山市禅城区祖庙路53号西祠胡同二手服装角落",
    "东莞市莞城区东城路54号水木清华二手精品店",
    "中山市石岐区孙文路55号北大未名古着商场",
    "珠海市香洲区情侣路56号清华水木二手服装风格店",
    "惠州市惠城区南坛路57号复旦古着中心",
    "江门市蓬江区建设路58号交大二手服装画廊",
    "肇庆市端州区天宁路59号同济古着角落",
    "清远市清城区北江路60号华科二手服装商场"
]

STORE_NAMES = [
    # Mandarin - Famous Chinese Second-hand Clothing Stores
    "闲鱼二手服装店", "转转古着店", "58同城二手服装", "赶集网二手时尚", "百姓网古着角落",
    "淘宝二手服装商场", "京东二手风格店", "拼多多古着精品店", "唯品会二手服装中心", "小红书二手潮流店",
    "抖音古着画廊", "快手二手服装角落", "微博二手精品店", "微信古着商场", "QQ二手服装风格店",
    "阿里巴巴二手中心", "腾讯古着中心", "百度二手服装精品店", "网易二手画廊", "搜狐古着中心",
    "新浪二手服装潮流店", "凤凰网二手商场", "今日头条古着时尚店", "知乎二手服装中心", "豆瓣二手角落",
    "天涯古着风格店", "猫扑二手服装中心", "西祠胡同二手精品店", "水木清华古着画廊", "北大未名二手服装商场",
    "清华水木二手服装精品店", "复旦古着时尚店", "交大二手服装中心", "同济二手服装店", "华科古着店",
    "武大二手服装中心", "中大二手时尚店", "厦大古着角落", "川大二手服装商场", "重大二手风格店",
    "南开古着精品店", "天大二手服装中心", "北航二手潮流店", "北理工古着画廊", "北邮二手服装角落",
    "北科大二手精品店", "北化工古着商场", "北林大二手服装风格店", "北农大二手中心", "北中医古着中心",
    "北外二手服装精品店", "北语二手画廊", "北二外古着中心", "北体大二手服装潮流店", "北音二手商场",
    "中戏古着时尚店", "中传二手服装中心", "中音二手角落", "中舞古着风格店", "中戏二手服装中心"
]

def get_item_price(item_name, category):
    """根据类别和商品类型确定价格（二手服装店）"""
    if category == "shirts_tops":
        return random.randint(20, 65)  # 20-65元
    elif category == "pants_bottoms":
        if "牛仔裤" in item_name:
            return random.randint(35, 75)  # 35-75元
        else:
            return random.randint(20, 45)  # 20-45元

def combine_item_with_store(item_name, store_name):
    """将商品名称与商店名称组合"""
    # 取商店名称的第一个词
    store_words = store_name.split()
    if store_words:
        store_prefix = store_words[0]
        # 与商品名称组合
        if "T恤" in item_name or "衬衫" in item_name:
            return f"{item_name} {store_prefix}"
        elif "裤" in item_name:
            return f"{item_name} {store_prefix}"
    return item_name

def get_random_logo():
    """获取随机标志"""
    logos = ["logo1.png", "logo2.png", "logo3.png"]
    return random.choice(logos)

def get_language_texts(language):
    """获取基于语言的文本"""
    # 只返回中文文本
    return {
        "title": "二手服装收据生成器",
        "mode_selection": "选择模式",
        "manual": "手动",
        "auto": "自动",
        "bold_text": "使用粗体文本",
        "store_name": "商店名称:",
        "upload_logo": "上传您的商店标志",
        "shopping_items": "设置购物商品",
        "item_count": "商品数量:",
        "generate_items": "生成商品",
        "item_list": "商品列表:",
        "distribution_stats": "分布统计:",
        "shirts": "上衣",
        "pants": "裤子",
        "items": "项",
        "use_current_date": "使用当前日期和时间",
        "selected_date": "选定日期:",
        "random_date": "随机生成的日期:",
        "subtotal": "小计:",
        "ppn": "税费 (11%):",
        "total": "总计:",
        "payment_method": "支付方式:",
        "generate_receipt": "生成收据",
        "download_receipt": "下载收据 PDF",
        "generate_multiple": "生成多个收据",
        "receipt_count": "要生成的收据数量:",
        "download_all": "下载所有收据 (ZIP)",
        "receipt_summary": "收据摘要:",
        "receipt": "收据",
        "date": "日期",
        "cashier": "收银员",
        "payment": "支付方式",
        "total_sales": "总销售额:",
        "average_per_receipt": "每张收据平均:",
        "about_app": "关于应用",
        "app_description": "此应用程序用于生成二手服装店购物收据。",
        "manual_description": "选择手动模式以设置收据详细信息，或选择自动模式以一次生成多个收据。",
        "distribution": "商品分布: 70% 上衣, 30% 裤子",
        "copyright": "© 2024 二手服装收据生成器",
        "pdf_options": "📄 PDF 选项",
        "separate_files": "单独文件 (ZIP)",
        "merged_pdf": "合并 PDF",
        "overlap_percentage": "重叠百分比",
        "download_merged": "📄 下载合并 PDF",
        "merge_success": "✅ {count} 张收据已合并，重叠 {overlap}%"
    }

def generate_random_date():
    # 使用当前日期和时间，改进格式
    current_date = datetime.now()
    
    # 随机选择2-3天前的日期，确保不会出现未来日期
    days_ago = random.choice([2, 3])  # 随机选择2或3天前
    past_date = current_date - timedelta(days=days_ago)
    
    # 使用月份名称的日期格式
    try:
        # 月份名称映射
        month_names = {
            1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
            7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
        }
        
        # 格式化日期：DD-MMM-YYYY (HH:MM:SS)
        day = past_date.day
        month = month_names[past_date.month]
        year = past_date.year
        time_str = past_date.strftime("%H:%M:%S")
        
        formatted_date = f"{day:02d}-{month}-{year}"
        return f"{formatted_date} ({time_str})"
        
    except Exception as e:
        # 如果出现错误，使用当前日期作为备用，但确保是过去日期
        fallback_date = current_date - timedelta(days=1)
        day = fallback_date.day
        month = month_names[fallback_date.month]
        year = fallback_date.year
        time_str = fallback_date.strftime("%H:%M:%S")
        
        formatted_date = f"{day:02d}-{month}-{year}"
        return f"{formatted_date} ({time_str})"

def apply_discount(items):
    discounted_items = []
    for item in items:
        if random.random() < 0.2:
            discount_percentage = random.choice([10, 15, 20, 25])
            original_price = item['price']
            discounted_price = round(original_price * (1 - discount_percentage/100))
            savings = original_price - discounted_price
            discounted_items.append({
                **item,
                'price': discounted_price,
                'hemat': savings,
                'original_price': original_price
            })
        else:
            discounted_items.append({**item, 'hemat': 0})
    return discounted_items

def create_receipt(store_name, items, total, payment_method, receipt_date, logo_path, use_bold=False, cashier_name=None, language="mandarin"):
    buffer = io.BytesIO()
    width, height = 45 * mm, 210 * mm
    c = canvas.Canvas(buffer, pagesize=(width, height))

    # 选择可用字体（优先本地TTF，其次CID字体，最后Helvetica）
    font = _pick_cjk_font(use_bold=use_bold, language=language)
    c.setFont(font, 8)

    left_indent = 2 * mm
    x = left_indent
    y = height - 5 * mm

    # 添加logo处理
    try:
        logo = ImageReader(logo_path)
        logo_width = 10 * mm
        logo_height = 10 * mm
        c.drawImage(logo, x, y - logo_height, width=logo_width, height=logo_height)
    except:
        # 如果logo不可用，跳过
        logo_width = 0
        logo_height = 0

    text_start = x + logo_width + 2 * mm

    # 随机选择商店地址
    store_address = random.choice(STORE_ADDRESSES)
    
    # 随机选择收据格式 (1-4)
    receipt_format = random.randint(1, 4)
    
    # 中文文本
    currency_symbol = "RMB"  # 使用RMB代替¥符号，避免编码问题
    currency_name = "元"
    thank_you = "谢谢惠顾"
    subtotal_text = "小计"
    ppn_text = "税费 (11%)"
    total_text = "总计"
    payment_text = "支付方式"
    item_count_text = "商品数量"
    qr_text = "二维码"
    npwp_text = "税号"
    phone_text = "电话"
    kasir_text = "收银员"
    description_text = "商品描述"
    qty_text = "数量"
    price_text = "价格"
    discount_text = "优惠"
    receipt_no_text = "收据号"
    
    c.setFont(font, 8)
    # 确保商店名称正确显示
    try:
        c.drawString(text_start, y, store_name)
    except:
        # 如果出现编码问题，使用默认名称
        c.drawString(text_start, y, "二手服装店")
    y -= 3*mm
    
    if receipt_format == 1:  # 带税号格式
        c.drawString(text_start, y, f"{npwp_text}: 00.178.137.2-604.000")
        y -= 3*mm
        c.drawString(text_start, y, "登记日期: 06-06-97")
        y -= 3*mm
    elif receipt_format == 2:  # 简单格式
        try:
            c.drawString(text_start, y, store_name)  # 使用传入的商店名称
        except:
            c.drawString(text_start, y, "二手服装店")
        y -= 3*mm
    elif receipt_format == 3:  # 带二维码格式
        c.drawString(text_start, y, f"{qr_text}: 二手-2024")
        y -= 3*mm
    else:  # 带大logo格式
        try:
            c.drawString(text_start, y, store_name)  # 使用传入的商店名称
        except:
            c.drawString(text_start, y, "二手服装店")
        y -= 3*mm
    
    c.drawString(text_start, y, store_address)
    y -= 3*mm
    # 改进电话号码显示
    phone_number = f"{random.randint(1000000, 9999999)}"
    c.drawString(text_start, y, f"{phone_text}: {phone_number}")
    y -= 8*mm

    c.setFont(font, 8)
    # 改进收据号显示
    receipt_number = f"{random.randint(1000, 9999)}"
    c.drawString(x, y, f"{receipt_date} No: {receipt_number}")
    if cashier_name:
        c.drawString(x, y - 3*mm, f"{kasir_text}: {cashier_name}")
        y -= 3*mm
    y -= 1*mm

    separator = '=' * int((width - 2*x) / c.stringWidth('=', font, 8))
    y -= 2*mm

    # 使用默认字体，避免字体问题
    c.setFont(font, 8)
    
    c.drawString(x, y, f"{description_text:<15} {qty_text:<3} {price_text}")
    y -= 3*mm
    c.drawString(x, y, separator)
    y -= 3*mm

    for item in items:
        name = item['name'][:15]
        quantity = item['quantity']
        price = item['price']
        item_total = price * quantity
        
        # 改进数字格式显示
        item_text = f"{name:<15} {quantity:>3} {currency_symbol} {item_total:>8}"
        c.drawString(x, y, item_text)
        y -= 3*mm
        
        if item.get('hemat', 0) > 0:
            original_price = item.get('original_price', price)
            hemat_text = f"{discount_text}: {currency_symbol} {item['hemat']}"
            c.setFillColorRGB(1, 0, 0)
            c.drawString(x + 2*mm, y, hemat_text)
            c.setFillColorRGB(0, 0, 0)
            y -= 3*mm

    y -= 1*mm
    c.drawString(x, y, separator)
    y -= 3*mm

    ppn = total * 0.11
    total_with_ppn = total + ppn

    # 改进总计显示格式
    c.drawString(x, y, f"{subtotal_text}: {currency_symbol} {total}")
    y -= 3*mm
    c.drawString(x, y, f"{ppn_text}: {currency_symbol} {ppn:.0f}")
    y -= 3*mm
    c.drawString(x, y, f"{total_text} (含税): {currency_symbol} {total_with_ppn:.0f}")
    y -= 3*mm
    c.drawString(x, y, f"{payment_text} - {payment_method}: {currency_symbol} {total_with_ppn:.0f}")
    y -= 3*mm
    # 改进长收据号显示
    long_receipt_number = f"{random.randint(100000000, 999999999)}"
    c.drawString(x, y, f"{receipt_no_text}: 收{long_receipt_number}")
    y -= 4*mm

    c.drawString(x, y, f"{item_count_text}: {len(items)}")
    y -= 4*mm

    # 使用支持中文的字体处理页脚
    try:
        c.setFont("SimSun", 8)
    except:
        c.setFont(font, 8)
    
    # 根据格式选择中文页脚
    if receipt_format == 1:
        footer_lines = [
            f"**{thank_you}**",
            "感谢您选择我们的二手服装店",
            "我们致力于为您提供优质的二手服装",
            "所有商品均经过严格质量检查",
            "电话: +86 021-1234567",
            "微信: +86 8123456789",
            "周一 - 周日 09:00 - 21:00",
            "邮箱: info@二手衣服.中国",
            "www.二手衣服.中国",
            "欢迎再次光临！"
        ]
    elif receipt_format == 2:
        footer_lines = [
            "**谢谢惠顾**",
            "感谢您购买我们的二手服装",
            "我们承诺提供最优质的二手服装服务",
            "如有任何问题，请随时联系我们",
            "电话: 021-9876543",
            "微信: 08187654321",
            "周一 - 周日 09:00-21:00",
            "邮箱: info@secondhand.cn",
            "www.secondhand.cn",
            "期待您的再次光临！"
        ]
    elif receipt_format == 3:
        footer_lines = [
            f"**{thank_you}**",
            "感谢您选择我们的古着店",
            "我们提供独特的古着服装体验",
            "每一件商品都有其独特的故事",
            f"{qr_text}: 二手-2024",
            "电话: 021-5556666",
            "微博: @thriftstore",
            "邮箱: hello@thriftstore.cn",
            "www.thriftstore.cn",
            "欢迎分享您的购物体验！"
        ]
    else:
        footer_lines = [
            "**谢谢惠顾**",
            "感谢您选择我们的二手服装商场",
            "我们提供多样化的二手服装选择",
            "会员卡可享受更多优惠",
            "电话: 021-7778888",
            "微信: 08199988877",
            "邮箱: info@二手衣服.中国",
            "www.二手衣服.中国",
            "期待您的再次光临！"
        ]

    for line in footer_lines:
        text_width = c.stringWidth(line, font, 8)
        c.drawString((width - text_width) / 2, y, line)
        y -= 3*mm

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer

def generate_random_items():
    num_items = random.randint(2, 3)
    items = []
    
    # 根据类别百分比计算商品数量
    num_shirts_tops = int(num_items * 0.70)  # 70%
    num_pants_bottoms = num_items - num_shirts_tops  # 30% (剩余)
    
    # 从每个类别中选择商品
    selected_shirts_tops = random.sample(SHIRTS_TOPS, min(num_shirts_tops, len(SHIRTS_TOPS)))
    selected_pants_bottoms = random.sample(PANTS_BOTTOMS, min(num_pants_bottoms, len(PANTS_BOTTOMS)))
    
    # 合并所有商品与类别信息
    all_selected = []
    
    for item in selected_shirts_tops:
        all_selected.append((item, "shirts_tops"))
    
    for item in selected_pants_bottoms:
        all_selected.append((item, "pants_bottoms"))
    
    # 随机化商品位置
    random.shuffle(all_selected)
    
    # 创建商品列表，包含价格和数量
    store_name = random.choice(STORE_NAMES)
    for item_name, category in all_selected:
        quantity = 1  # 所有商品数量一致为1
        price = get_item_price(item_name, category)
        combined_name = combine_item_with_store(item_name, store_name)
        
        items.append({
            "name": combined_name,
            "quantity": quantity,
            "price": price,
            "category": category
        })

    return apply_discount(items)

def generate_random_receipts(num_receipts, store_name, logo_path, use_bold):
    receipts = []
    
    for _ in range(num_receipts):
        items = generate_random_items()
        receipt_date = generate_random_date()
        cashier = random.choice(CASHIERS)
        subtotal = sum(item['quantity'] * item['price'] for item in items)
        payment_method = random.choice(["微信支付", "支付宝", "银联", "现金", "银行卡", "信用卡"])
        
        # 随机选择logo
        random_logo = get_random_logo()
        
        pdf_buffer = create_receipt(
            store_name,
            items,
            subtotal,
            payment_method,
            receipt_date,
            random_logo,
            use_bold,
            cashier,
            "mandarin"
        )
        
        receipts.append({
            'buffer': pdf_buffer,
            'date': receipt_date,
            'cashier': cashier,
            'items': items,
            'total': subtotal + (subtotal * 0.11),
            'payment_method': payment_method,
            'language': "mandarin"
        })

    return receipts

def create_zip_file(receipts):
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
        for i, receipt in enumerate(receipts):
            timestamp = receipt['date'].replace('/', '').replace(':', '').replace(' ', '_').replace('(', '').replace(')', '')
            filename = f"receipt_{timestamp}_cashier_{receipt['cashier']}.pdf"
            zip_file.writestr(filename, receipt['buffer'].getvalue())
        
        summary = "收据摘要:\n\n"
        for i, receipt in enumerate(receipts, 1):
            summary += f"收据 {i}:\n"
            summary += f"日期: {receipt['date']}\n"
            summary += f"收银员: {receipt['cashier']}\n"
            summary += f"支付方式: {receipt['payment_method']}\n"
            summary += f"总计: ¥ {receipt['total']:,.2f}\n"
            summary += f"商品数量: {len(receipt['items'])}\n\n"
        
        zip_file.writestr("summary.txt", summary)

    zip_buffer.seek(0)
    return zip_buffer

def merge_pdfs_with_overlap(receipts, overlap_percentage=0.3):
    """
    Merge PDF files with overlap functionality.
    overlap_percentage: 0.0 to 1.0, determines how much overlap between pages
    """
    if len(receipts) <= 1:
        return receipts[0]['buffer'] if receipts else None
    
    # 首先进行简单合并，无重叠
    merger = PdfMerger()
    
    for receipt in receipts:
        pdf_buffer = receipt['buffer']
        pdf_buffer.seek(0)
        merger.append(pdf_buffer)
    
    # Create final merged PDF
    merged_buffer = io.BytesIO()
    merger.write(merged_buffer)
    merger.close()
    merged_buffer.seek(0)
    
    return merged_buffer

def create_overlapping_receipts_pdf(receipts, overlap_percentage=0.3):
    """
    Create a single PDF with multiple receipts overlapping on the same page.
    This approach creates a new PDF with all receipts positioned with overlap.
    """
    if len(receipts) <= 1:
        return receipts[0]['buffer'] if receipts else None
    
    # Create a new PDF with multiple receipts
    buffer = io.BytesIO()
    width, height = 45 * mm, 210 * mm
    c = canvas.Canvas(buffer, pagesize=(width, height))
    
    # Calculate positions for overlapping receipts
    page_height = height
    overlap_height = page_height * overlap_percentage
    visible_height = page_height - overlap_height
    
    for i, receipt in enumerate(receipts):
        # Calculate Y position for this receipt
        y_offset = i * visible_height
        
        # If this receipt would go beyond page height, start a new page
        if y_offset + page_height > height:
            c.showPage()
            c = canvas.Canvas(buffer, pagesize=(width, height))
            y_offset = 0
        
        # Create a new canvas for this receipt
        receipt_buffer = receipt['buffer']
        receipt_buffer.seek(0)
        
        # For now, we'll just add receipts sequentially
        # In a more advanced implementation, we could extract content and reposition it
        c.drawString(2*mm, height - y_offset - 10*mm, f"收据 {i+1}: {receipt['date']}")
        c.drawString(2*mm, height - y_offset - 13*mm, f"收银员: {receipt['cashier']}")
        c.drawString(2*mm, height - y_offset - 16*mm, f"总计: ¥ {receipt['total']:,.2f}")
        
        # Add separator
        c.line(2*mm, height - y_offset - 18*mm, width - 2*mm, height - y_offset - 18*mm)
    
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer

def create_multiple_receipts_pdf(num_receipts=2, store_name=None, logo_path=None, use_bold=False, language="mandarin"):
    """
    Create a single PDF with multiple receipts, each with random content.
    Each receipt will have its own header, items, and footer.
    """
    buffer = io.BytesIO()
    width, height = 45 * mm, 210 * mm
    c = canvas.Canvas(buffer, pagesize=(width, height))
    
    # Calculate receipt height and spacing
    receipt_height = height / num_receipts  # Divide page into equal parts
    spacing = 5 * mm  # Space between receipts
    
    for receipt_num in range(num_receipts):
        # Calculate Y position for this receipt
        y_start = height - (receipt_num * receipt_height) - 5 * mm
        
        # 中文文本
        currency_symbol = "RMB"  # 使用RMB代替¥符号，避免编码问题
        thank_you = "谢谢惠顾"
        subtotal_text = "小计"
        ppn_text = "税费 (11%)"
        total_text = "总计"
        payment_text = "支付方式"
        item_count_text = "商品数量"
        qr_text = "二维码"
        npwp_text = "税号"
        phone_text = "电话"
        kasir_text = "收银员"
        description_text = "商品描述"
        qty_text = "数量"
        price_text = "价格"
        discount_text = "优惠"
        receipt_no_text = "收据号"
        
        # Header
            # 选择可用字体（优先本地TTF，其次CID字体）
        font = _pick_cjk_font(use_bold=use_bold, language=language)
        
        left_indent = 2 * mm
        x = left_indent
        
        # Random store name and address for this receipt
        current_store_name = random.choice(STORE_NAMES)
        current_store_address = random.choice(STORE_ADDRESSES)
        
        # 随机收据格式
        receipt_format = random.randint(1, 4)
        
        # 添加logo处理
        try:
            logo = ImageReader(random_logo)
            logo_width = 8 * mm  # 较小的标志
            logo_height = 8 * mm
            c.drawImage(logo, x, y - logo_height, width=logo_width, height=logo_height)
        except:
            # 如果logo不可用，跳过
            logo_width = 0
            logo_height = 0
        
        text_start = x + logo_width + 2 * mm
        
        c.setFont(font, 6)  # Smaller font
        # 确保商店名称正确显示
        try:
            c.drawString(text_start, y, current_store_name)
        except:
            c.drawString(text_start, y, "二手服装店")
        y -= 2*mm
        
        if receipt_format == 1:  # 带税号格式
            c.drawString(text_start, y, f"{npwp_text}: 00.178.137.2-604.000")
            y -= 2*mm
            c.drawString(text_start, y, "登记日期: 06-06-97")
            y -= 2*mm
        elif receipt_format == 2:  # 简单格式
            try:
                c.drawString(text_start, y, current_store_name)
            except:
                c.drawString(text_start, y, "二手服装店")
            y -= 2*mm
        elif receipt_format == 3:  # 带二维码格式
            c.drawString(text_start, y, f"{qr_text}: 二手-2024")
            y -= 2*mm
        else:  # 带大logo格式
            try:
                c.drawString(text_start, y, current_store_name)
            except:
                c.drawString(text_start, y, "二手服装店")
            y -= 2*mm
        
        c.drawString(text_start, y, current_store_address)
        y -= 2*mm
        c.drawString(text_start, y, f"{phone_text}: {random.randint(1000000, 9999999)}")
        y -= 4*mm
        
        # Receipt details
        c.setFont(font, 6)
        c.drawString(x, y, f"{receipt_date} No: {random.randint(1000, 9999)}")
        c.drawString(x, y - 2*mm, f"{kasir_text}: {cashier}")
        y -= 2*mm
        y -= 1*mm
        
        separator = '=' * int((width - 2*x) / c.stringWidth('=', font, 6))
        y -= 1*mm
        
        # 使用默认字体，避免字体问题
        c.setFont(font, 6)
        
        c.drawString(x, y, f"{description_text:<12} {qty_text:<2} {price_text}")
        y -= 2*mm
        c.drawString(x, y, separator)
        y -= 2*mm
        
        # Items (limited to 2-3 items per receipt)
        max_items = min(len(items), 3)
        for i in range(max_items):
            item = items[i]
            name = item['name'][:12]  # Shorter name
            quantity = item['quantity']
            price = item['price']
            item_total = price * quantity
            
            # 改进数字格式显示
            item_text = f"{name:<12} {quantity:>2} {currency_symbol} {item_total:>6}"
            c.drawString(x, y, item_text)
            y -= 2*mm
            
            if item.get('hemat', 0) > 0:
                hemat_text = f"{discount_text}: {currency_symbol} {item['hemat']}"
                c.setFillColorRGB(1, 0, 0)
                c.drawString(x + 1*mm, y, hemat_text)
                c.setFillColorRGB(0, 0, 0)
                y -= 2*mm
        
        y -= 1*mm
        c.drawString(x, y, separator)
        y -= 2*mm
        
        # Totals
        ppn = subtotal * 0.11
        total_with_ppn = subtotal + ppn
        
        # 改进总计显示格式
        c.drawString(x, y, f"{subtotal_text}: {currency_symbol} {subtotal}")
        y -= 2*mm
        c.drawString(x, y, f"{ppn_text}: {currency_symbol} {ppn:.0f}")
        y -= 2*mm
        c.drawString(x, y, f"{total_text}: {currency_symbol} {total_with_ppn:.0f}")
        y -= 2*mm
        c.drawString(x, y, f"{payment_text}: {payment_method}")
        y -= 2*mm
        c.drawString(x, y, f"{receipt_no_text}: 收{random.randint(100000000, 999999999)}")
        y -= 2*mm
        
        c.drawString(x, y, f"{item_count_text}: {len(items)}")
        y -= 2*mm
        
        # Footer (simplified) - 使用默认字体
        c.setFont(font, 6)
        
        if receipt_format == 1:
            footer_lines = [f"**{thank_you}**", "感谢您选择我们的二手服装店", "我们致力于为您提供优质的二手服装"]
        elif receipt_format == 2:
            footer_lines = ["**谢谢惠顾**", "感谢您购买我们的二手服装", "我们承诺提供最优质的二手服装服务"]
        elif receipt_format == 3:
            footer_lines = [f"**{thank_you}**", "感谢您选择我们的古着店", "我们提供独特的古着服装体验"]
        else:
            footer_lines = ["**谢谢惠顾**", "感谢您选择我们的二手服装商场", "我们提供多样化的二手服装选择"]
        
        for line in footer_lines:
            text_width = c.stringWidth(line, font, 6)
            c.drawString((width - text_width) / 2, y, line)
            y -= 2*mm
        
        # Add separator between receipts (except for last receipt)
        if receipt_num < num_receipts - 1:
            y -= 2*mm
            c.line(2*mm, y, width - 2*mm, y)
    
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer

# 语言选择（仅中文）
language = "mandarin"
texts = get_language_texts(language)

st.title(texts["title"])

mode = st.radio(texts["mode_selection"], [texts["manual"], texts["auto"]])
use_bold = st.checkbox(texts["bold_text"], value=True)
store_name = st.text_input(texts["store_name"], random.choice(STORE_NAMES))
uploaded_logo = st.file_uploader(texts["upload_logo"], type=["png", "jpg", "jpeg"])
if uploaded_logo is not None:
    logo_path = "temp_logo.png"
    with open(logo_path, "wb") as f:
        f.write(uploaded_logo.getbuffer())
else:
    logo_path = get_random_logo()

if 'items' not in st.session_state:
    st.session_state['items'] = []
if 'cashier' not in st.session_state:
    st.session_state['cashier'] = random.choice(CASHIERS)

if mode == texts["manual"]:
    st.subheader(texts["shopping_items"])
    num_items = st.number_input(texts["item_count"], min_value=1, max_value=3, value=2, step=1)

    if st.button(texts["generate_items"]):
        st.session_state['items'] = []
        
        # 根据类别百分比计算商品数量
        num_shirts_tops = int(num_items * 0.70)  # 70%
        num_pants_bottoms = num_items - num_shirts_tops  # 30% (剩余)
        
        # 从每个类别中选择商品
        selected_shirts_tops = random.sample(SHIRTS_TOPS, min(num_shirts_tops, len(SHIRTS_TOPS)))
        selected_pants_bottoms = random.sample(PANTS_BOTTOMS, min(num_pants_bottoms, len(PANTS_BOTTOMS)))
        
        # 合并并随机化
        all_selected = []
        for item in selected_shirts_tops:
            all_selected.append((item, "shirts_tops"))
        for item in selected_pants_bottoms:
            all_selected.append((item, "pants_bottoms"))
        
        random.shuffle(all_selected)
        
        # 创建商品，包含价格
        store_name = random.choice(STORE_NAMES)
        for item_name, category in all_selected:
            quantity = 1  # 所有商品数量一致为1
            price = get_item_price(item_name, category)
            combined_name = combine_item_with_store(item_name, store_name)
            
            st.session_state['items'].append({
                "name": combined_name,
                "quantity": quantity,
                "price": price,
                "category": category
            })
        
        st.session_state['items'] = apply_discount(st.session_state['items'])

    if st.session_state['items']:
        st.write(texts["item_list"])
        
        # 计算类别统计
        shirts_tops_count = sum(1 for item in st.session_state['items'] if item.get('category') == 'shirts_tops')
        pants_bottoms_count = sum(1 for item in st.session_state['items'] if item.get('category') == 'pants_bottoms')
        total_items = len(st.session_state['items'])
        
        st.write(f"📊 {texts['distribution_stats']}")
        st.write(f"👕 {texts['shirts']}: {shirts_tops_count} {texts['items']} ({shirts_tops_count/total_items*100:.1f}%)")
        st.write(f"👖 {texts['pants']}: {pants_bottoms_count} {texts['items']} ({pants_bottoms_count/total_items*100:.1f}%)")
        
        for item in st.session_state['items']:
            category_icon = "👕" if item.get('category') == 'shirts_tops' else "👖"
            if item.get('hemat', 0) > 0:
                st.write(f"{category_icon} {item['name']} - 数量: {item['quantity']} - "
                         f"价格: ¥ {item['price']:,} "
                         f"(优惠: ¥ {item['hemat']:,})")
            else:
                st.write(f"{category_icon} {item['name']} - 数量: {item['quantity']} - "
                         f"价格: ¥ {item['price']:,}")

    use_current_date = st.checkbox(texts["use_current_date"], value=False)
    if use_current_date:
        # 使用当前日期，格式一致
        current_date = datetime.now()
        
        # 月份名称映射
        month_names = {
            1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
            7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
        }
        
        day = current_date.day
        month = month_names[current_date.month]
        year = current_date.year
        time_str = current_date.strftime("%H:%M:%S")
        
        receipt_date = f"{day:02d}-{month}-{year} ({time_str})"
        st.write(f"{texts['selected_date']} {receipt_date}")
    else:
        receipt_date = generate_random_date()
        st.write(f"{texts['random_date']} {receipt_date}")

    if st.session_state['items']:
        subtotal = sum(item['quantity'] * item['price'] for item in st.session_state['items'])
        ppn = subtotal * 0.11
        total = subtotal + ppn

        st.write(f"{texts['subtotal']} ¥ {subtotal:,.2f}")
        st.write(f"{texts['ppn']} ¥ {ppn:,.2f}")
        st.write(f"{texts['total']} ¥ {total:,.2f}")

        payment_methods = ["微信支付", "支付宝", "银联", "现金", "银行卡", "信用卡"]
        payment_method = st.selectbox(texts["payment_method"], payment_methods)

        if st.button(texts["generate_receipt"]):
            pdf_buffer = create_receipt(
                store_name,
                st.session_state['items'],
                subtotal,
                payment_method,
                receipt_date,
                logo_path,
                use_bold,
                st.session_state['cashier'],
                language # 传递选定的语言
            )

            st.download_button(
                label=texts["download_receipt"],
                data=pdf_buffer,
                file_name=f"receipt_{receipt_date.replace('/', '').replace(':', '').replace(' ', '_').replace('(', '').replace(')', '')}.pdf",
                mime="application/pdf"
            )

elif mode == texts["auto"]:
    st.subheader(texts["generate_multiple"])

    num_receipts = st.number_input(texts["receipt_count"], min_value=1, max_value=50, value=5)
    
    # Add merge options
    col1, col2 = st.columns(2)
    with col1:
        merge_option = st.radio(texts["pdf_options"], [texts["separate_files"], texts["merged_pdf"], "简单合并", "多收据单文件"])
    with col2:
        if merge_option == texts["merged_pdf"]:
            overlap_percentage = st.slider(texts["overlap_percentage"], min_value=0.0, max_value=0.8, value=0.3, step=0.1, help="收据页面之间的重叠百分比")
        elif merge_option == "多收据单文件":
            receipts_per_file = st.number_input("每个文件的收据数量", min_value=2, max_value=5, value=2, step=1, help="在单个PDF文件中生成的收据数量")

    if st.button(texts["generate_receipt"]):
        if merge_option == texts["separate_files"]:
            receipts = generate_random_receipts(num_receipts, store_name, logo_path, use_bold)
            zip_buffer = create_zip_file(receipts)
            
            st.download_button(
                label=texts["download_all"],
                data=zip_buffer,
                file_name="secondhand_receipts.zip",
                mime="application/zip"
            )
        elif merge_option == texts["merged_pdf"]:
            receipts = generate_random_receipts(num_receipts, store_name, logo_path, use_bold)
            # 创建重叠PDF
            merged_pdf = create_overlapping_receipts_pdf(receipts, overlap_percentage)
            
            st.download_button(
                label=texts["download_merged"],
                data=merged_pdf,
                file_name=f"overlapping_receipts_{int(overlap_percentage*100)}%.pdf",
                mime="application/pdf"
            )
            
            st.success(texts["merge_success"].format(count=num_receipts, overlap=int(overlap_percentage*100)))
        elif merge_option == "简单合并":
            receipts = generate_random_receipts(num_receipts, store_name, logo_path, use_bold)
            # 简单合并，无重叠
            merged_pdf = merge_pdfs_with_overlap(receipts)
            
            st.download_button(
                label="📄 下载简单合并 PDF",
                data=merged_pdf,
                file_name="simple_merged_receipts.pdf",
                mime="application/pdf"
            )
            
            st.success(f"✅ {num_receipts} 张收据合并成功")
        else:  # 多收据单文件
            # 计算需要多少个文件
            num_files = (num_receipts + receipts_per_file - 1) // receipts_per_file
            
            # 生成多个PDF文件，每个文件包含多个收据
            all_pdfs = []
            for file_num in range(num_files):
                receipts_in_this_file = min(receipts_per_file, num_receipts - file_num * receipts_per_file)
                pdf_buffer = create_multiple_receipts_pdf(receipts_in_this_file, store_name, logo_path, use_bold, language)
                all_pdfs.append(pdf_buffer)
            
            if len(all_pdfs) == 1:
                # 单个文件
                st.download_button(
                    label=f"📄 下载 {receipts_per_file} 张收据文件",
                    data=all_pdfs[0],
                    file_name=f"multiple_receipts_{receipts_per_file}_per_file.pdf",
                    mime="application/pdf"
                )
            else:
                # 多个文件 - 创建ZIP
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for i, pdf_buffer in enumerate(all_pdfs):
                        filename = f"multiple_receipts_file_{i+1}.pdf"
                        zip_file.writestr(filename, pdf_buffer.getvalue())
                
                st.download_button(
                    label=f"📄 下载 {len(all_pdfs)} 个文件 (ZIP)",
                    data=zip_buffer,
                    file_name=f"multiple_receipts_{receipts_per_file}_per_file.zip",
                    mime="application/zip"
                )
            
            st.success(f"✅ 生成了 {num_receipts} 张收据，每个文件包含随机内容")
            st.write(f"📄 每个文件包含 {receipts_per_file} 张收据，具有不同的:")
            st.write("   • 商店名称和地址")
            st.write("   • 商品和价格")
            st.write("   • 收银员和日期")
            st.write("   • 语言（中文）")
            st.write("   • 收据格式和标志")

st.markdown("---")
st.markdown(f"### {texts['about_app']}")
st.write(texts["app_description"])
st.write(texts["manual_description"])
st.write(f"📊 {texts['distribution']}")
st.write(texts["copyright"])
