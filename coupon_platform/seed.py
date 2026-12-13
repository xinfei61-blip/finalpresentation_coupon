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

        # 1. 建立五大高頻生活消費分類 (速食 / 飲料 / 便利商店 / 火鍋餐廳 / 甜點冰品)
        fastfood_cat = Category(
            name='速食',
            slug='fastfood',
            icon='bi-egg-fried',
            description='漢堡、炸雞、比薩等高頻熱門連鎖速食餐廳專屬優惠'
        )
        beverage_cat = Category(
            name='飲料',
            slug='beverage',
            icon='bi-cup-straw',
            description='手搖飲、鮮果茶、連鎖咖啡等每日下午茶必備好康'
        )
        convenience_cat = Category(
            name='便利商店',
            slug='convenience',
            icon='bi-shop-window',
            description='7-ELEVEN、全家咖啡寄杯、霜淇淋買一送一與超商限時特價'
        )
        restaurant_cat = Category(
            name='火鍋餐廳',
            slug='restaurant',
            icon='bi-fire',
            description='王品鍋物、築間、爭鮮壽司等聚餐餐廳滿額贈與買一送一'
        )
        dessert_cat = Category(
            name='甜點冰品',
            slug='dessert',
            icon='bi-snow2',
            description='Mister Donut、COLD STONE 酷聖石與療癒甜點冰品折扣'
        )
        db.session.add_all([fastfood_cat, beverage_cat, convenience_cat, restaurant_cat, dessert_cat])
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
            },
            {
                'username': '7eleven_tw',
                'email': '711@dealhub.com',
                'password': '711123',
                'brand_name': '7-ELEVEN',
                'category_name': '便利商店',
                'logo_url': 'https://images.unsplash.com/photo-1534723452862-4c874018d66d?w=150&auto=format&fit=crop&q=80',
                'description': 'CITY CAFE、酷聖霜、雪淋霜與 OPENPOINT 行動隨時取天天優惠。',
                'phone': '0800-008-711',
                'address': '全台 7-ELEVEN 門市'
            },
            {
                'username': 'familymart_tw',
                'email': 'fami@dealhub.com',
                'password': 'fami123',
                'brand_name': '全家 FamilyMart',
                'category_name': '便利商店',
                'logo_url': 'https://images.unsplash.com/photo-1604719312566-8912e9227c6a?w=150&auto=format&fit=crop&q=80',
                'description': 'Fami!ce 霜淇淋、Let’s Café 隨買跨店取與康康五超值好康。',
                'phone': '0800-221-363',
                'address': '全台全家便利商店門市'
            },
            {
                'username': 'wowprime_tw',
                'email': 'wowprime@dealhub.com',
                'password': 'wow123',
                'brand_name': '王品集團（聚／青花驕／牛排）',
                'category_name': '火鍋餐廳',
                'logo_url': 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=150&auto=format&fit=crop&q=80',
                'description': '旗下涵蓋聚日式鍋物、青花驕、和牛涮、王品牛排等，聚餐首選品牌。',
                'phone': '0800-071-198',
                'address': '全台門市／王品瘋美食／Uber Eats'
            },
            {
                'username': 'sushiexpress_tw',
                'email': 'sushi@dealhub.com',
                'password': 'sushi123',
                'brand_name': '爭鮮迴轉壽司／PLUS',
                'category_name': '火鍋餐廳',
                'logo_url': 'https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=150&auto=format&fit=crop&q=80',
                'description': '產地直送新鮮握壽司、定食8 與 MAGiC TOUCH，配合行動支付優惠多。',
                'phone': '0800-012-000',
                'address': '全台爭鮮指定門市'
            },
            {
                'username': 'jhujian_tw',
                'email': 'jhujian@dealhub.com',
                'password': 'jhu123',
                'brand_name': '築間幸福鍋物／燒肉Smile',
                'category_name': '火鍋餐廳',
                'logo_url': 'https://images.unsplash.com/photo-1544025162-d76694265947?w=150&auto=format&fit=crop&q=80',
                'description': '營業至凌晨的人氣鍋物與個人燒肉品牌，會員享聯名贈禮與壽星回饋。',
                'phone': '04-2246-5588',
                'address': '全台築間集團門市'
            },
            {
                'username': 'misterdonut_tw',
                'email': 'donut@dealhub.com',
                'password': 'donut123',
                'brand_name': 'Mister Donut',
                'category_name': '甜點冰品',
                'logo_url': 'https://images.unsplash.com/photo-1551024601-bec78aea704b?w=150&auto=format&fit=crop&q=80',
                'description': 'Q 彈波堤甜甜圈與季節限定聯名，歡樂購物節多入超值組合。',
                'phone': '0800-527-000',
                'address': '全台 Mister Donut 專櫃門市'
            },
            {
                'username': 'coldstone_tw',
                'email': 'coldstone@dealhub.com',
                'password': 'cs123',
                'brand_name': 'COLD STONE 酷聖石',
                'category_name': '甜點冰品',
                'logo_url': 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=150&auto=format&fit=crop&q=80',
                'description': '現點現拌美式拌冰，週一週三買一送一及桶裝分享日最受歡迎。',
                'phone': '0800-001-677',
                'address': '全台 COLD STONE 門市'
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
            },
            # === 便利商店分類 (7-11 / 全家) ===
            {
                'merchant': merchant_objects['7eleven_tw'],
                'category': convenience_cat,
                'title': '7-ELEVEN 酷聖霜「買 1 送 1」＋ 雪淋霜第 2 支 $10',
                'description': '雙12 ＆ 聖誕超商冰品強檔！12/11–12/13、12/18–12/20 酷聖霜享買一送一，雪淋霜享第 2 支 10 元。',
                'image_url': 'https://images.unsplash.com/photo-1501443762994-82bd5dace89a?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買 1 送 1',
                'promo_code': '門市限定直折',
                'external_url': 'https://www.7-11.com.tw/',
                'original_price': 118.0,
                'discount_price': 59.0,
                'savings_amount': 59.0,
                'start_date': now - timedelta(days=1),
                'end_date': now + timedelta(days=11),
                'total_quantity': 600,
                'redeemed_count': 145,
                'max_per_user': 3,
                'terms': '1. 活動波段：12/11–12/13 與 12/18–12/20。\n2. 酷聖霜享買一送一，雪淋霜享第 2 支 $10 元。\n3. 限有販售霜淇淋之 7-ELEVEN 指定門市。',
                'views_count': 890,
                'clicks_count': 230
            },
            {
                'merchant': merchant_objects['7eleven_tw'],
                'category': convenience_cat,
                'title': 'CITY CAFE 特大杯美式「買 12 送 12」行動隨時取',
                'description': '雙12 咖啡囤貨必搶！7-ELEVEN OPENPOINT App 行動隨時取推出 CITY CAFE 特大杯美式買 12 送 12 半價組合。',
                'image_url': 'https://images.unsplash.com/photo-1511920170033-f8396924c348?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買 12 送 12',
                'promo_code': 'OPENPOINT隨時取',
                'external_url': 'https://www.7-11.com.tw/',
                'original_price': 1440.0,
                'discount_price': 720.0,
                'savings_amount': 720.0,
                'start_date': now - timedelta(days=2),
                'end_date': now + timedelta(days=14),
                'total_quantity': 500,
                'redeemed_count': 188,
                'max_per_user': 2,
                'terms': '1. 透過 OPENPOINT App 行動隨時取購買並可跨店分次兌換。\n2. 實際檔期與兌換期限依 App 畫面顯示為準。\n3. 每會員限購組數依官方規定。',
                'views_count': 1120,
                'clicks_count': 340
            },
            {
                'merchant': merchant_objects['familymart_tw'],
                'category': convenience_cat,
                'title': '全家 Fami!ce 霜淇淋 2 支 $55 ＋ 晚間單支特價 $29',
                'description': '12/11–12/15 限時 5 天不限口味 2 支只要 $55（均價 $27.5）；至 1/4 前每天 17:00–20:59 單支特價 $29！',
                'image_url': 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '2 支 $55',
                'promo_code': '全家門市直購',
                'external_url': 'https://www.family.com.tw/',
                'original_price': 98.0,
                'discount_price': 55.0,
                'savings_amount': 43.0,
                'start_date': now - timedelta(days=3),
                'end_date': now + timedelta(days=25),
                'total_quantity': 600,
                'redeemed_count': 164,
                'max_per_user': 3,
                'terms': '1. 12/11–12/15 不限口味 2 支 $55。\n2. 每天 17:00–20:59 晚間時段單支特價 $29（至 2027/1/4）。\n3. 限設有 Fami!ce 霜淇淋機台之門市。',
                'views_count': 960,
                'clicks_count': 275
            },
            # === 火鍋餐廳分類 (王品 / 爭鮮 / 築間) ===
            {
                'merchant': merchant_objects['wowprime_tw'],
                'category': restaurant_cat,
                'title': 'Uber Eats「聚日式鍋物／青花驕」指定鍋物買一送一',
                'description': '聚日式鍋物「和風昆布雪花豬肉鍋 $258」與青花驕「驕心涼拌酸辣粉套餐 $249」外送買一送一（至 12/15）！',
                'image_url': 'https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '鍋物買1送1',
                'promo_code': 'UberEats買一送一',
                'external_url': 'https://www.wowprime.com/',
                'original_price': 516.0,
                'discount_price': 258.0,
                'savings_amount': 258.0,
                'start_date': now - timedelta(days=4),
                'end_date': now + timedelta(days=6),
                'total_quantity': 300,
                'redeemed_count': 112,
                'max_per_user': 2,
                'terms': '1. 即日起至 2026/12/15 於 Uber Eats 訂購指定品項享買一送一。\n2. 石二鍋／12mini 同步享 Uber One 會員指定加菜買一送一或 8 折。\n3. 另憑「王品瘋美食」App 可領強鍋季加菜禮包。',
                'views_count': 870,
                'clicks_count': 260
            },
            {
                'merchant': merchant_objects['wowprime_tw'],
                'category': restaurant_cat,
                'title': '王品牛排 12 月內用兩客套餐款待「龍蝦・嫩煎鮮魚」',
                'description': '年末聚餐約會首選！12 月底前至王品牛排內用兩客套餐，出示官網活動畫面或打卡即款待價值破千元龍蝦主餐。',
                'image_url': 'https://images.unsplash.com/photo-1544025162-d76694265947?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '免費贈龍蝦',
                'promo_code': '出示官網畫面',
                'external_url': 'https://www.wangsteak.com.tw/',
                'original_price': 1089.0,
                'discount_price': 0.0,
                'savings_amount': 1000.0,
                'start_date': now - timedelta(days=8),
                'end_date': now + timedelta(days=22),
                'total_quantity': 200,
                'redeemed_count': 48,
                'max_per_user': 1,
                'terms': '1. 2026/12/31 前平日或假日內用消費兩客套餐，出示官網活動畫面或拍照打卡。\n2. 每桌限款待乙份「龍蝦・嫩煎鮮魚」。\n3. 需另計 10% 服務費，詳情依王品牛排官網為準。',
                'views_count': 740,
                'clicks_count': 198
            },
            {
                'merchant': merchant_objects['sushiexpress_tw'],
                'category': restaurant_cat,
                'title': '【代碼 到爭鮮吃一波】iPASS MONEY 滿 $299 現折 $50',
                'description': '於 iPASS MONEY App 輸入優惠代碼「到爭鮮吃一波」，至爭鮮迴轉壽司／PLUS／定食8 單筆滿 $299 回饋 $50！',
                'image_url': 'https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '滿額折 $50',
                'promo_code': '到爭鮮吃一波',
                'external_url': 'https://www.sushiexpress.com.tw/',
                'original_price': 299.0,
                'discount_price': 249.0,
                'savings_amount': 50.0,
                'start_date': now - timedelta(days=8),
                'end_date': now + timedelta(days=22),
                'total_quantity': 400,
                'redeemed_count': 132,
                'max_per_user': 2,
                'terms': '1. 於 iPASS MONEY App 輸入代碼「到爭鮮吃一波」領券（至 2026/12/31，總限量 2 萬張）。\n2. 另有 12/20 前內用北海道干貝握壽司 2 貫特價 $80 元。\n3. 適用爭鮮迴轉壽司、爭鮮PLUS、定食8、MAGiC TOUCH。',
                'views_count': 690,
                'clicks_count': 185
            },
            {
                'merchant': merchant_objects['jhujian_tw'],
                'category': restaurant_cat,
                'title': '築間／燒肉Smile 滿千贈「寶雅 88 折券」＋ 壽星加碼禮',
                'description': '單筆消費滿 $1,000 累積會員即贈寶雅線上買 88 折券序號；當月壽星再享會員點數 10 點或同桌 88 折！',
                'image_url': 'https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '滿千送88折',
                'promo_code': '築間會員累積',
                'external_url': 'https://www.jhujian.com.tw/',
                'original_price': 1000.0,
                'discount_price': 880.0,
                'savings_amount': 120.0,
                'start_date': now - timedelta(days=8),
                'end_date': now + timedelta(days=22),
                'total_quantity': 250,
                'redeemed_count': 62,
                'max_per_user': 2,
                'terms': '1. 12 月期間於築間幸福鍋物／燒肉Smile 消費滿千元並累積會員即贈券。\n2. 本格和牛燒肉放題當日壽星享同桌 88 折。\n3. 詳情依築間官網會員規定為準。',
                'views_count': 510,
                'clicks_count': 128
            },
            # === 甜點冰品分類 (Mister Donut / COLD STONE) ===
            {
                'merchant': merchant_objects['misterdonut_tw'],
                'category': dessert_cat,
                'title': '歡樂購物節：任選 6 入甜甜圈 $209／8 入 $259（現省 $77）',
                'description': '12/8–12/13 限時甜甜圈狂歡！任選 6 個只要 $209（原價 $252），任選 8 個只要 $259（原價 $336）。',
                'image_url': 'https://images.unsplash.com/photo-1551024601-bec78aea704b?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '8入 $259',
                'promo_code': '門市現場選購',
                'external_url': 'https://www.misterdonut.com.tw/',
                'original_price': 336.0,
                'discount_price': 259.0,
                'savings_amount': 77.0,
                'start_date': now - timedelta(days=1),
                'end_date': now + timedelta(days=4),
                'total_quantity': 350,
                'redeemed_count': 104,
                'max_per_user': 2,
                'terms': '1. 活動期間 2026/12/08–12/13 限當場一次領取。\n2. 7-ELEVEN 門市專櫃與外送平台不適用。\n3. 實際品項依現場架上供應為準。',
                'views_count': 780,
                'clicks_count': 215
            },
            {
                'merchant': merchant_objects['coldstone_tw'],
                'category': dessert_cat,
                'title': 'COLD STONE 週一／週三「中杯以上冰淇淋買一送一」',
                'description': '每週一、週三至酷聖石門市點購中杯以上冰淇淋同尺寸買一送一！12/18 更加碼冬季桶裝分享日買一送一。',
                'image_url': 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '買一送一',
                'promo_code': '週一/三買一送一',
                'external_url': 'https://www.coldstone.com.tw/',
                'original_price': 320.0,
                'discount_price': 160.0,
                'savings_amount': 160.0,
                'start_date': now - timedelta(days=8),
                'end_date': now + timedelta(days=22),
                'total_quantity': 400,
                'redeemed_count': 138,
                'max_per_user': 3,
                'terms': '1. 至 2026/12/31 止每週一、週三享中杯以上同尺寸買一送一（脆餅、桶裝除外）。\n2. 12/18 當天特別推出「桶裝冰淇淋買一送一」。\n3. OPENPOINT 會員 6 點亦可兌換買一送一券。',
                'views_count': 840,
                'clicks_count': 242
            },
            {
                'merchant': merchant_objects['coldstone_tw'],
                'category': dessert_cat,
                'title': '指定直營門市平日 17:00 後「宇治脆脆霜淇淋」買一送一',
                'description': '抹茶控必吃！全台 17 間指定直營門市週一至週五 17:00 後點購宇治脆脆霜淇淋享單品買一送一。',
                'image_url': 'https://images.unsplash.com/photo-1497034825429-c343d7c6a68f?w=600&auto=format&fit=crop&q=80',
                'discount_tag': '平日買1送1',
                'promo_code': '平日17點後買1送1',
                'external_url': 'https://www.coldstone.com.tw/',
                'original_price': 200.0,
                'discount_price': 100.0,
                'savings_amount': 100.0,
                'start_date': now - timedelta(days=8),
                'end_date': now + timedelta(days=30),
                'total_quantity': 200,
                'redeemed_count': 54,
                'max_per_user': 2,
                'terms': '1. 活動期間 2026/12/01–2027/03/31 週一至週五 17:00 後適用。\n2. 限全台 17 間指定直營門市。\n3. 不可與其他優惠合併使用。',
                'views_count': 460,
                'clicks_count': 119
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
