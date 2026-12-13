import os
import sys

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

from datetime import timedelta
from app import create_app
from extensions import db
from models import User, MerchantProfile, Category, Coupon, Redemption
from utils import tw_now

app = create_app()

def seed(drop=True):
    with app.app_context():
        if drop:
            print("🌱 正在重置資料庫與預設假資料...")
            db.drop_all()
        db.create_all()

        # 若已存在分類資料且非強制重置，則略過
        if not drop and Category.query.first():
            return

        # 1. 建立兩大核心垂直分類 (聚焦速食與飲料)
        fastfood_cat = Category(
            name='速食',
            slug='fastfood',
            icon='bi-egg-fried',
            description='漢堡、炸雞、薯條等高頻熱門連鎖速食餐廳專屬優惠'
        )
        beverage_cat = Category(
            name='飲料',
            slug='beverage',
            icon='bi-cup-straw',
            description='手搖飲、手作鮮果茶、醇厚拿鐵等每日下午茶必備好康'
        )
        db.session.add_all([fastfood_cat, beverage_cat])
        db.session.flush()

        # 2. 建立 RBAC 系統帳號
        # 平台管理員 (Admin)
        admin_user = User(username='admin', email='admin@dealhub.com', role='admin')
        admin_user.set_password('admin123')
        db.session.add(admin_user)

        # 測試消費者 (Consumer)
        demo_consumer = User(username='user_demo', email='demo@dealhub.com', role='consumer')
        demo_consumer.set_password('user123')
        
        consumer2 = User(username='alex_foodie', email='alex@dealhub.com', role='consumer')
        consumer2.set_password('alex123')
        db.session.add_all([demo_consumer, consumer2])
        db.session.flush()

        # 商家帳號 (Merchants)
        merchants_data = [
            {
                'username': 'mcd_tw',
                'email': 'mcd@dealhub.com',
                'password': 'mcd123',
                'brand_name': '麥當勞 McDonald\'s',
                'category_name': '速食',
                'logo_url': 'https://images.unsplash.com/photo-1552566626-52f8b828add9?w=150&auto=format&fit=crop&q=80',
                'description': '全球知名連鎖速食品牌，提供經典大麥克、金黃薯條與麥克鷄塊。',
                'phone': '0800-211-321',
                'address': '全台門市適用'
            },
            {
                'username': 'kfc_tw',
                'email': 'kfc@dealhub.com',
                'password': 'kfc123',
                'brand_name': '肯德基 KFC',
                'category_name': '速食',
                'logo_url': 'https://images.unsplash.com/photo-1513639776629-7b61b0ac49cb?w=150&auto=format&fit=crop&q=80',
                'description': '經典咔啦脆雞、吮指嫩雞與香濃原味蛋撻，炸雞愛好者的第一選擇。',
                'phone': '0800-068-007',
                'address': '全台門市適用'
            },
            {
                'username': 'burgerking_tw',
                'email': 'bk@dealhub.com',
                'password': 'bk123',
                'brand_name': '漢堡王 Burger King',
                'category_name': '速食',
                'logo_url': 'https://images.unsplash.com/photo-1571091718767-18b5b1457add?w=150&auto=format&fit=crop&q=80',
                'description': '火烤純牛肉漢堡權威，經典華堡多汁飽滿，獨家美味令人回味無窮。',
                'phone': '0800-251-281',
                'address': '全台門市適用'
            },
            {
                'username': 'milksha_tw',
                'email': 'milksha@dealhub.com',
                'password': 'milksha123',
                'brand_name': '迷客夏 Milksha',
                'category_name': '飲料',
                'logo_url': 'https://images.unsplash.com/photo-1544787219-7f47ccb76574?w=150&auto=format&fit=crop&q=80',
                'description': '堅持使用綠光牧場鮮奶，招牌珍珠紅茶拿鐵與大甲芋頭鮮奶深受喜愛。',
                'phone': '06-200-8800',
                'address': '全台指定門市'
            },
            {
                'username': 'macu_tw',
                'email': 'macu@dealhub.com',
                'password': 'macu123',
                'brand_name': '麻古茶坊 MACU',
                'category_name': '飲料',
                'logo_url': 'https://images.unsplash.com/photo-1517256064527-09c73fc73e38?w=150&auto=format&fit=crop&q=80',
                'description': '鮮果手搖引領潮流，芝芝芒果果粒、柳橙果粒茶新鮮現榨口感絕佳。',
                'phone': '0800-888-888',
                'address': '全台指定門市'
            },
            {
                'username': '50lan_tw',
                'email': '50lan@dealhub.com',
                'password': '50lan123',
                'brand_name': '50嵐',
                'category_name': '飲料',
                'logo_url': 'https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=150&auto=format&fit=crop&q=80',
                'description': '台灣老牌經典手搖品牌，四季春珍波椰（1號）與黃金烏龍茶香四溢。',
                'phone': '02-2345-6789',
                'address': '全台門市適用'
            },
            {
                'username': 'coco_tw',
                'email': 'coco@dealhub.com',
                'password': 'coco123',
                'brand_name': 'CoCo 都可',
                'category_name': '飲料',
                'logo_url': 'https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=150&auto=format&fit=crop&q=80',
                'description': '主打珍珠奶茶、芒果綠茶與百香雙響炮，每月推出超值銅板回饋活動。',
                'phone': '0800-001-888',
                'address': '全台指定門市適用'
            },
            {
                'username': 'mos_tw',
                'email': 'mos@dealhub.com',
                'password': 'mos123',
                'brand_name': '摩斯漢堡 MOS Burger',
                'category_name': '速食',
                'logo_url': 'https://images.unsplash.com/photo-1550547660-d9450f859349?w=150&auto=format&fit=crop&q=80',
                'description': '主打米漢堡與紅茶的日系精緻速食，定期推出 MOS Order APP 專屬優惠碼。',
                'phone': '0800-208-128',
                'address': '全台門市適用'
            },
            {
                'username': 'pizzahut_tw',
                'email': 'pizzahut@dealhub.com',
                'password': 'ph123',
                'brand_name': '必勝客 Pizza Hut',
                'category_name': '速食',
                'logo_url': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?w=150&auto=format&fit=crop&q=80',
                'description': '個人比薩、鬆厚派對比薩與德國芝心腸，提供豐富 5 碼優惠代碼。',
                'phone': '02-412-9889',
                'address': '全台門市適用'
            },
            {
                'username': 'napoli_tw',
                'email': 'napoli@dealhub.com',
                'password': 'napoli123',
                'brand_name': '拿坡里披薩・炸雞',
                'category_name': '速食',
                'logo_url': 'https://images.unsplash.com/photo-1626082927389-6cd097cdc6ec?w=150&auto=format&fit=crop&q=80',
                'description': '被披薩耽誤的炸雞店！現點現炸義式脆皮炸雞與大披薩超值回饋。',
                'phone': '0800-076-666',
                'address': '全台門市（西湖店除外）'
            },
            {
                'username': 'starbucks_tw',
                'email': 'starbucks@dealhub.com',
                'password': 'sbx123',
                'brand_name': '星巴克 Starbucks',
                'category_name': '飲料',
                'logo_url': 'https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=150&auto=format&fit=crop&q=80',
                'description': '經典拿鐵、星冰樂與季節星沁爽，週一好友分享與外送第二杯半價不定期登場。',
                'phone': '0800-000-482',
                'address': '全台指定門市／外送平台'
            },
            {
                'username': 'kebuke_tw',
                'email': 'kebuke@dealhub.com',
                'password': 'kebuke123',
                'brand_name': '可不可熟成紅茶 KEBUKE',
                'category_name': '飲料',
                'logo_url': 'https://images.unsplash.com/photo-1544787219-7f47ccb76574?w=150&auto=format&fit=crop&q=80',
                'description': '以熟成紅茶、胭脂紅茶、春芽奶茶聞名，冬季更推出焙茶烏龍系列。',
                'phone': '04-2326-0988',
                'address': '全台門市／Uber Eats'
            }
        ]

        merchant_objects = {}
        for m_data in merchants_data:
            user = User(username=m_data['username'], email=m_data['email'], role='merchant')
            user.set_password(m_data['password'])
            db.session.add(user)
            db.session.flush()

            profile = MerchantProfile(
                user_id=user.id,
                brand_name=m_data['brand_name'],
                category_name=m_data['category_name'],
                logo_url=m_data['logo_url'],
                description=m_data['description'],
                phone=m_data['phone'],
                address=m_data['address'],
                contact_email=m_data['email']
            )
            db.session.add(profile)
            db.session.flush()
            merchant_objects[m_data['username']] = profile

        # 3. 建立 2026 年 12 月真實可用之速食與飲料優惠券 (含真實門市代碼與官方連結)
        now = tw_now()
        coupons_data = [
            {
                'merchant': merchant_objects['mcd_tw'],
                'category': fastfood_cat,
                'title': '得來速 VIP 卡 +$10 享小薯／冰淇淋／薯餅 3 選 1',
                'description': '至麥當勞得來速車道消費出示得來速貴賓卡（或官網畫面），加價 $10 即享人氣小點三選一！',
                'image_url': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '加購現省 $30',
                'promo_code': '得來速VIP',
                'external_url': 'https://www.mcdonalds.com/tw/zh-tw/whats-new.html',
                'original_price': 40.0,
                'discount_price': 10.0,
                'savings_amount': 30.0,
                'start_date': now - timedelta(days=10),
                'end_date': now + timedelta(days=22),
                'total_quantity': 500,
                'redeemed_count': 68,
                'max_per_user': 3,
                'terms': '1. 至麥當勞得來速車道點餐出示官方得來速 VIP 卡畫面即可使用。\n2. 本活動優惠期間至 2026/12/31 止。\n3. 小薯／蛋捲冰淇淋／薯餅三選一（依時段供應為準）。',
                'views_count': 620,
                'clicks_count': 135
            },
            {
                'merchant': merchant_objects['kfc_tw'],
                'category': fastfood_cat,
                'title': '【代碼 50566】買咔啦雞腿堡送原味脆雞堡',
                'description': '肯德基官方 5 碼優惠代碼！官網預訂快取、自助點餐機或臨櫃報代碼 50566 立即享有雙堡優惠。',
                'image_url': 'https://images.unsplash.com/photo-1626082927389-6cd097cdc6ec?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買堡送堡',
                'promo_code': '50566',
                'external_url': 'https://www.kfcclub.com.tw/Coupon',
                'original_price': 210.0,
                'discount_price': 115.0,
                'savings_amount': 95.0,
                'start_date': now - timedelta(days=5),
                'end_date': now + timedelta(days=22),
                'total_quantity': 300,
                'redeemed_count': 94,
                'max_per_user': 2,
                'terms': '1. 於肯德基官網「優惠券專區」或門市自助點餐機輸入 5 碼代碼 50566。\n2. 實際供應與效期以肯德基官方系統當期公告為準。\n3. 部份特殊門市（機場、台鐵）恕不適用。',
                'views_count': 780,
                'clicks_count': 210
            },
            {
                'merchant': merchant_objects['burgerking_tw'],
                'category': fastfood_cat,
                'title': '【代碼 P0390】4 塊雞塊買一送一（特價 $55）',
                'description': '漢堡王年終吃堡狂歡真實優惠券！門市櫃檯或自助點餐機輸入代碼 P0390，即享 4 塊雞塊買一送一。',
                'image_url': 'https://images.unsplash.com/photo-1562967914-608f82629710?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買一送一',
                'promo_code': 'P0390',
                'external_url': 'https://www.burgerking.com.tw/category/coupon',
                'original_price': 110.0,
                'discount_price': 55.0,
                'savings_amount': 55.0,
                'start_date': now - timedelta(days=7),
                'end_date': now + timedelta(days=23),
                'total_quantity': 400,
                'redeemed_count': 112,
                'max_per_user': 2,
                'terms': '1. 結帳時於櫃檯報代碼 P0390 或於自助點餐機輸入優惠碼即可使用。\n2. 活動有效至 2027/01/01 止。\n3. 機場、科學園區、兒童樂園等特殊店點不適用。',
                'views_count': 840,
                'clicks_count': 240
            },
            {
                'merchant': merchant_objects['burgerking_tw'],
                'category': fastfood_cat,
                'title': '【代碼 P0700】1+1 銅板自由配只要 $49',
                'description': '4塊雞塊／洋蔥圈／辣薯球／薯餅（4選1）搭配小杯飲料／熱紅茶（2選1），超省銅板價！',
                'image_url': 'https://images.unsplash.com/photo-1550547660-d9450f859349?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '1+1 $49',
                'promo_code': 'P0700',
                'external_url': 'https://www.burgerking.com.tw/category/coupon',
                'original_price': 85.0,
                'discount_price': 49.0,
                'savings_amount': 36.0,
                'start_date': now - timedelta(days=7),
                'end_date': now + timedelta(days=23),
                'total_quantity': 400,
                'redeemed_count': 89,
                'max_per_user': 3,
                'terms': '1. 門市點餐機輸入代碼 P0700 或櫃檯出示畫面即可點餐。\n2. 活動有效至 2027/01/01 止。\n3. 不得與其他優惠併用。',
                'views_count': 690,
                'clicks_count': 165
            },
            {
                'merchant': merchant_objects['burgerking_tw'],
                'category': beverage_cat,
                'title': '【代碼 P0540】中杯飲料買一送一（特價 $38）',
                'description': '漢堡王真實優惠碼！報代碼 P0540 享中杯冷飲買一送一，兩杯只要 38 元（平均一杯 19 元）。',
                'image_url': 'https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買一送一',
                'promo_code': 'P0540',
                'external_url': 'https://www.burgerking.com.tw/category/coupon',
                'original_price': 76.0,
                'discount_price': 38.0,
                'savings_amount': 38.0,
                'start_date': now - timedelta(days=5),
                'end_date': now + timedelta(days=23),
                'total_quantity': 350,
                'redeemed_count': 76,
                'max_per_user': 2,
                'terms': '1. 結帳時於櫃檯報代碼 P0540 或點餐機輸入即可適用。\n2. 活動有效至 2027/01/01 止。\n3. 部分門市依現場飲品供應為準。',
                'views_count': 540,
                'clicks_count': 142
            },
            {
                'merchant': merchant_objects['coco_tw'],
                'category': beverage_cat,
                'title': '12月銅板價回饋：大杯珍珠奶茶特價 $39',
                'description': '重現 10 年前銅板價！大杯珍珠奶茶只要 $39 元（芒果綠茶同步特價 $29），門市與都可訂皆適用。',
                'image_url': 'https://images.unsplash.com/photo-1558857563-b37df2dd319a?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '特價 $39',
                'promo_code': '門市/都可訂',
                'external_url': 'https://www.coco-tea.com/',
                'original_price': 60.0,
                'discount_price': 39.0,
                'savings_amount': 21.0,
                'start_date': now - timedelta(days=8),
                'end_date': now + timedelta(days=22),
                'total_quantity': 500,
                'redeemed_count': 134,
                'max_per_user': 3,
                'terms': '1. 整個 12 月期間於 CoCo 門市臨櫃或「都可訂」線上點單直接享優惠價。\n2. 外送平台價格依平台公告為主。\n3. 實際參與門市以官方公告為準。',
                'views_count': 910,
                'clicks_count': 260
            },
            {
                'merchant': merchant_objects['macu_tw'],
                'category': beverage_cat,
                'title': 'Uber Eats 指定「高山金萱茶／柚香紅萱」買一送一',
                'description': '麻古茶坊人氣茶飲外送限定買一送一！透過 Uber Eats 點購指定品項即享優惠（至 12/13 止）。',
                'image_url': 'https://images.unsplash.com/photo-1546173159-315724a31696?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買一送一',
                'promo_code': 'UberEats買一送一',
                'external_url': 'https://www.macutea.com.tw/',
                'original_price': 70.0,
                'discount_price': 35.0,
                'savings_amount': 35.0,
                'start_date': now - timedelta(days=4),
                'end_date': now + timedelta(days=4),
                'total_quantity': 200,
                'redeemed_count': 63,
                'max_per_user': 2,
                'terms': '1. 即日起至 2026/12/13 止於 Uber Eats 平台訂購適用。\n2. 限同品項買一送一，數量有限售完為止。\n3. 實際外送範圍與門店優惠依 Uber Eats App 顯示為準。',
                'views_count': 580,
                'clicks_count': 148
            },
            {
                'merchant': merchant_objects['milksha_tw'],
                'category': beverage_cat,
                'title': '聖誕雙杯 $99 組合：太妃伯爵布朗拿鐵＋醇濃鮮奶茶',
                'description': '迷客夏 12 月聖誕檔期雙杯百元有找！主打新品搭配指定中杯醇濃鮮奶茶只要 $99 元。',
                'image_url': 'https://images.unsplash.com/photo-1517256064527-09c73fc73e38?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '雙杯 $99',
                'promo_code': '聖誕雙杯99',
                'external_url': 'https://www.milksha.com/',
                'original_price': 140.0,
                'discount_price': 99.0,
                'savings_amount': 41.0,
                'start_date': now - timedelta(days=1),
                'end_date': now + timedelta(days=16),
                'total_quantity': 250,
                'redeemed_count': 41,
                'max_per_user': 2,
                'terms': '1. 迷客夏官方聖誕活動檔期預計 12/23–12/25 於門市推出，詳情以門市公告為準。\n2. 指定搭配中杯醇濃鮮奶茶。\n3. 不可與其他優惠活動併用。',
                'views_count': 470,
                'clicks_count': 115
            },
            {
                'merchant': merchant_objects['kfc_tw'],
                'category': fastfood_cat,
                'title': '【代碼 50478】六塊經典桶特價 $299',
                'description': '肯德基超人氣 6 塊咔啦脆雞派對桶！官網或點餐機輸入 5 碼代碼 50478，現省超過百元。',
                'image_url': 'https://images.unsplash.com/photo-1513639776629-7b61b0ac49cb?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '6塊桶 $299',
                'promo_code': '50478',
                'external_url': 'https://www.kfcclub.com.tw/Coupon',
                'original_price': 414.0,
                'discount_price': 299.0,
                'savings_amount': 115.0,
                'start_date': now - timedelta(days=5),
                'end_date': now + timedelta(days=22),
                'total_quantity': 300,
                'redeemed_count': 87,
                'max_per_user': 2,
                'terms': '1. 於肯德基官網優惠券專區或點餐機輸入 50478 即可點餐。\n2. 部位依現場供應為準。\n3. 特殊門市（機場、台鐵）不適用。',
                'views_count': 710,
                'clicks_count': 195
            },
            {
                'merchant': merchant_objects['kfc_tw'],
                'category': fastfood_cat,
                'title': '【代碼 16504】草莓起司冰淇淋大福＋蛋撻＋無糖綠 $85',
                'description': 'Line 購物合作隱藏代碼！草莓起司冰淇淋大福×1＋原味蛋撻×1＋小杯無糖綠茶×1 只要 $85（至 12/31）。',
                'image_url': 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '隱藏版 $85',
                'promo_code': '16504',
                'external_url': 'https://www.kfcclub.com.tw/Coupon',
                'original_price': 132.0,
                'discount_price': 85.0,
                'savings_amount': 47.0,
                'start_date': now - timedelta(days=8),
                'end_date': now + timedelta(days=22),
                'total_quantity': 250,
                'redeemed_count': 66,
                'max_per_user': 2,
                'terms': '1. 點餐機或官網優惠券專區輸入代碼 16504。\n2. 有效期限至 2026/12/31。\n3. 限上午 10:30 後正餐時段使用。',
                'views_count': 540,
                'clicks_count': 138
            },
            {
                'merchant': merchant_objects['kfc_tw'],
                'category': fastfood_cat,
                'title': '【代碼 16505】青花椒咔啦雞腿堡＋脆薯＋綠茶 $138',
                'description': '遠傳合作專屬優惠代碼！青花椒香麻咔啦雞腿堡×1＋小香酥脆薯×1＋小無糖綠茶×1 特價 $138。',
                'image_url': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '套餐 $138',
                'promo_code': '16505',
                'external_url': 'https://www.kfcclub.com.tw/Coupon',
                'original_price': 195.0,
                'discount_price': 138.0,
                'savings_amount': 57.0,
                'start_date': now - timedelta(days=6),
                'end_date': now + timedelta(days=22),
                'total_quantity': 250,
                'redeemed_count': 52,
                'max_per_user': 2,
                'terms': '1. 於肯德基官網或自助點餐機輸入 16505 即可使用。\n2. 限正餐時段供應。\n3. 不得與其他優惠併用。',
                'views_count': 460,
                'clicks_count': 112
            },
            {
                'merchant': merchant_objects['kfc_tw'],
                'category': fastfood_cat,
                'title': '【代碼 16698】咔啦脆雞＋QQ球(10)＋蛋撻＋可樂 $130',
                'description': '個人飽足神券！咔啦脆雞×1＋雙色轉轉QQ球×10＋原味蛋撻×1＋小可樂×1 只要 $130（至 12/20）。',
                'image_url': 'https://images.unsplash.com/photo-1626082927389-6cd097cdc6ec?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '4件組 $130',
                'promo_code': '16698',
                'external_url': 'https://www.kfcclub.com.tw/Coupon',
                'original_price': 192.0,
                'discount_price': 130.0,
                'savings_amount': 62.0,
                'start_date': now - timedelta(days=4),
                'end_date': now + timedelta(days=11),
                'total_quantity': 200,
                'redeemed_count': 71,
                'max_per_user': 2,
                'terms': '1. 於肯德基官網優惠券專區或點餐機輸入 16698。\n2. 有效期限至 2026/12/20。\n3. 部份特殊門市不適用。',
                'views_count': 590,
                'clicks_count': 152
            },
            {
                'merchant': merchant_objects['burgerking_tw'],
                'category': fastfood_cat,
                'title': '【代碼 P0703】雙堡自由配 2 顆只要 $129',
                'description': '小華堡、雙起士牛肉堡、花生培根脆雞堡、洋蔥圈烤牛堡（4 選 2），兩顆漢堡只要 $129！',
                'image_url': 'https://images.unsplash.com/photo-1571091718767-18b5b1457add?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '雙堡 $129',
                'promo_code': 'P0703',
                'external_url': 'https://www.burgerking.com.tw/category/coupon',
                'original_price': 218.0,
                'discount_price': 129.0,
                'savings_amount': 89.0,
                'start_date': now - timedelta(days=7),
                'end_date': now + timedelta(days=23),
                'total_quantity': 300,
                'redeemed_count': 96,
                'max_per_user': 2,
                'terms': '1. 門市點餐機輸入 P0703 或櫃檯出示代碼即可點購。\n2. 活動有效至 2027/01/01 止。\n3. 機場、科學園區、兒童樂園店不適用。',
                'views_count': 640,
                'clicks_count': 170
            },
            {
                'merchant': merchant_objects['mos_tw'],
                'category': fastfood_cat,
                'title': '【代碼 122509】早餐經典蛋堡三選一＋薯餅＋大冰紅 $79',
                'description': '摩斯漢堡聖誕倒數月曆 12/9–12/13 限定！透過 MOS Order APP 或點餐機輸入 122509 即享超值早餐。',
                'image_url': 'https://images.unsplash.com/photo-1525351484163-7529414344d8?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '早餐 $79',
                'promo_code': '122509',
                'external_url': 'https://www.mos.com.tw/',
                'original_price': 115.0,
                'discount_price': 79.0,
                'savings_amount': 36.0,
                'start_date': now - timedelta(days=1),
                'end_date': now + timedelta(days=4),
                'total_quantity': 200,
                'redeemed_count': 45,
                'max_per_user': 2,
                'terms': '1. 活動期間 2026/12/09–12/13 早餐時段（10:30 前）適用。\n2. 需於 MOS Order APP 或門市自助點餐機輸入優惠碼 122509。\n3. 不可與其他優惠併用。',
                'views_count': 430,
                'clicks_count': 118
            },
            {
                'merchant': merchant_objects['mos_tw'],
                'category': beverage_cat,
                'title': '康普蒟蒻冰茶買一送一（兩杯 $75）＋ 週二大杯咖啡 $49',
                'description': '摩斯聖誕歲末歡聚餐！12/1–12/15 門市直接點購康普蒟蒻冰茶享買一送一，12 月每週二大杯摩斯咖啡 $49。',
                'image_url': 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買一送一',
                'promo_code': '門市直接點',
                'external_url': 'https://www.mos.com.tw/',
                'original_price': 150.0,
                'discount_price': 75.0,
                'savings_amount': 75.0,
                'start_date': now - timedelta(days=8),
                'end_date': now + timedelta(days=6),
                'total_quantity': 250,
                'redeemed_count': 59,
                'max_per_user': 2,
                'terms': '1. 康普蒟蒻冰茶買一送一活動至 2026/12/15 止，門市臨櫃點餐即可。\n2. 每週二大杯摩斯咖啡 $49 優惠至 12 月底。\n3. 依門市實際供應為準。',
                'views_count': 390,
                'clicks_count': 95
            },
            {
                'merchant': merchant_objects['pizzahut_tw'],
                'category': fastfood_cat,
                'title': '【代碼 16559】好運 1+1 雙 6 吋鬆厚比薩只要 $149',
                'description': '必勝客 12 月超殺個人餐！A 區（章魚燒／總匯／松露金薯）＋ B 區（夏威夷／彩蔬鮮菇）兩顆 6 吋比薩只要 $149。',
                'image_url': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '雙比薩 $149',
                'promo_code': '16559',
                'external_url': 'https://www.pizzahut.com.tw/',
                'original_price': 250.0,
                'discount_price': 149.0,
                'savings_amount': 101.0,
                'start_date': now - timedelta(days=5),
                'end_date': now + timedelta(days=22),
                'total_quantity': 300,
                'redeemed_count': 83,
                'max_per_user': 2,
                'terms': '1. 於必勝客官網／PK 雙饗卡 APP 輸入優惠代碼 16559 或至門市出示。\n2. 限外帶或指定通路使用。\n3. 不得與其他折扣併用。',
                'views_count': 610,
                'clicks_count': 158
            },
            {
                'merchant': merchant_objects['napoli_tw'],
                'category': fastfood_cat,
                'title': '「翅在必得」小披薩＋4 隻義式炸雞翅特價 $199（原價 $550）',
                'description': '拿坡里 36 折限時狂殺！小披薩（可選口味）搭配 4 隻原味／辣味義式炸雞翅只要 $199（至 12/10 止）。',
                'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '36折 $199',
                'promo_code': '門市外帶/內用',
                'external_url': 'https://www.0800076666.com.tw/',
                'original_price': 550.0,
                'discount_price': 199.0,
                'savings_amount': 351.0,
                'start_date': now - timedelta(days=6),
                'end_date': now + timedelta(days=1),
                'total_quantity': 200,
                'redeemed_count': 121,
                'max_per_user': 2,
                'terms': '1. 活動期間至 2026/12/10 止，全台拿坡里門市（西湖店除外）適用。\n2. 外帶／內用皆適用，加價 $100 可升級大披薩。\n3. 不可與其他優惠併用。',
                'views_count': 820,
                'clicks_count': 245
            },
            {
                'merchant': merchant_objects['starbucks_tw'],
                'category': beverage_cat,
                'title': 'foodpanda 外送「太妃核果那堤／蜜柚紅茶」第二杯半價',
                'description': '冬季必喝聖誕太妃核果那堤！即日起至 12/14 於 foodpanda 點購大杯以上指定飲品享第二杯半價。',
                'image_url': 'https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '第2杯半價',
                'promo_code': 'foodpanda直折',
                'external_url': 'https://www.starbucks.com.tw/',
                'original_price': 320.0,
                'discount_price': 240.0,
                'savings_amount': 80.0,
                'start_date': now - timedelta(days=5),
                'end_date': now + timedelta(days=5),
                'total_quantity': 400,
                'redeemed_count': 108,
                'max_per_user': 3,
                'terms': '1. 即日起至 2026/12/14 透過 foodpanda 外送平台點購大杯以上指定品項。\n2. 另有 12/28 前門市特大杯星沁爽單一價 $99 元。\n3. 實際庫存依外送平台顯示為準。',
                'views_count': 760,
                'clicks_count': 204
            },
            {
                'merchant': merchant_objects['kebuke_tw'],
                'category': beverage_cat,
                'title': 'Uber Eats「胭脂紅茶／春芽奶茶／熟成奶茶」買一送一',
                'description': '可不可熟成紅茶 12 月外送強檔！即日起至 12/15 於 Uber Eats 下單指定三大招牌飲品享同品項買一送一。',
                'image_url': 'https://images.unsplash.com/photo-1544787219-7f47ccb76574?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買一送一',
                'promo_code': 'UberEats買一送一',
                'external_url': 'https://www.kebuke.com/',
                'original_price': 120.0,
                'discount_price': 60.0,
                'savings_amount': 60.0,
                'start_date': now - timedelta(days=4),
                'end_date': now + timedelta(days=6),
                'total_quantity': 300,
                'redeemed_count': 91,
                'max_per_user': 2,
                'terms': '1. 即日起至 2026/12/15 止於 Uber Eats 點購以 2 的倍數下單享買一送一。\n2. 限同品項、同容量與冰塊甜度設定。\n3. 實際適用門市依外送平台為準。',
                'views_count': 680,
                'clicks_count': 185
            },
            {
                'merchant': merchant_objects['coco_tw'],
                'category': beverage_cat,
                'title': 'foodpanda 指定大杯奶茶／果茶買一送一（至 12/30）',
                'description': 'CoCo 都可外送再加碼！即日起至 12/30 透過 foodpanda 點購指定大杯飲品同享買一送一優惠。',
                'image_url': 'https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '外送買1送1',
                'promo_code': 'foodpanda買一送一',
                'external_url': 'https://www.coco-tea.com/',
                'original_price': 120.0,
                'discount_price': 60.0,
                'savings_amount': 60.0,
                'start_date': now - timedelta(days=5),
                'end_date': now + timedelta(days=21),
                'total_quantity': 350,
                'redeemed_count': 77,
                'max_per_user': 3,
                'terms': '1. 即日起至 2026/12/30 止透過 foodpanda 點購指定系列。\n2. 另每週三官方 LINE 好友日可領取買一送一券。\n3. 依各門市外送平台實際顯示為準。',
                'views_count': 530,
                'clicks_count': 134
            }
        ]

        created_coupons = []
        for c_data in coupons_data:
            c = Coupon(
                merchant_id=c_data['merchant'].id,
                category_id=c_data['category'].id,
                title=c_data['title'],
                description=c_data['description'],
                image_url=c_data['image_url'],
                discount_tag=c_data['discount_tag'],
                promo_code=c_data.get('promo_code'),
                external_url=c_data.get('external_url'),
                original_price=c_data['original_price'],
                discount_price=c_data['discount_price'],
                savings_amount=c_data['savings_amount'],
                start_date=c_data['start_date'],
                end_date=c_data['end_date'],
                total_quantity=c_data['total_quantity'],
                redeemed_count=c_data['redeemed_count'],
                max_per_user=c_data['max_per_user'],
                terms_and_conditions=c_data['terms'],
                is_active=True,
                views_count=c_data['views_count'],
                clicks_count=c_data['clicks_count']
            )
            db.session.add(c)
            created_coupons.append(c)

        db.session.flush()

        # 4. 為測試消費者 (user_demo) 注入幾筆已核銷紀錄以展示「我的錢包」省錢視覺化成就感
        demo_redemptions = [
            {
                'coupon': created_coupons[0], # 麥當勞省 30
                'amount': 30.0,
                'days_ago': 4
            },
            {
                'coupon': created_coupons[1], # 肯德基省 95
                'amount': 95.0,
                'days_ago': 2
            },
            {
                'coupon': created_coupons[5], # CoCo 省 21
                'amount': 21.0,
                'days_ago': 1
            },
            {
                'coupon': created_coupons[6], # 麻古省 35
                'amount': 35.0,
                'days_ago': 0
            }
        ]

        for r_item in demo_redemptions:
            redemption = Redemption(
                redemption_code=Redemption.generate_code(),
                user_id=demo_consumer.id,
                coupon_id=r_item['coupon'].id,
                saved_amount=r_item['amount'],
                redeemed_at=now - timedelta(days=r_item['days_ago']),
                status='completed',
                notes='歷史核銷成功示範'
            )
            db.session.add(redemption)

        db.session.commit()
        print("✅ 測試資料植入成功！")
        print("-----------------------------------------------------------------")
        print("📋 預設帳號與密碼清單：")
        print(" 1. 平台管理員 (Admin)   : admin@dealhub.com / admin123")
        print(" 2. 麥當勞商家 (Merchant): mcd@dealhub.com   / mcd123")
        print(" 3. 肯德基商家 (Merchant): kfc@dealhub.com   / kfc123")
        print(" 4. 迷客夏商家 (Merchant): milksha@dealhub.com / milksha123")
        print(" 5. 一般消費者 (Consumer): demo@dealhub.com  / user123 (已具備錢包省錢紀錄)")
        print("-----------------------------------------------------------------")

if __name__ == '__main__':
    seed()
