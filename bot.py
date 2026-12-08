import os
from database import (
    init_db,
    save_user,
    create_order,
    update_order,
    get_orders,
    get_stats
)
from pathlib import Path
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]

BASE_DIR = Path(__file__).resolve().parent
PRODUCT_DIR = BASE_DIR / "products"

CATEGORIES = {
    "programming": (
        "高级编程与软件工程",
        ["Python 高级编程", "Java 与 Spring Boot",
         "C# 与 .NET", "C/C++ 系统编程",
         "Go 语言开发", "数据结构与算法"]
    ),
    "ai": (
        "人工智能与数据科学",
        ["机器学习", "深度学习", "大语言模型",
         "数据分析", "计算机视觉"]
    ),
    "research": (
        "学术研究与专业文献",
        ["科研方法", "学术论文写作",
         "数学与统计", "工程技术"]
    ),
    "language": (
        "全球语言与国际教育",
        ["英语", "日语", "韩语",
         "德语", "法语", "国际教育"]
    ),
    "career": (
        "职业发展与技术认证",
        ["职业规划", "技术面试",
         "专业认证", "项目管理"]
    ),
    "projects": (
        "原创教程与实战项目",
        ["软件开发", "网站开发",
         "自动化工具", "AI 实战项目"]
    )
}

PRODUCTS = {
    "SH0001": {
        "name": "Python 高级编程入门",
        "description": "列表推导式、异常处理与异步编程测试样章",
        "price": 50,
        "file": "python_guide.pdf"
    }
}


def main_menu():
    keyboard = [
        [InlineKeyboardButton(
            value[0], callback_data=f"cat:{key}"
        )]
        for key, value in CATEGORIES.items()
    ]
    return InlineKeyboardMarkup(keyboard)

   
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    save_user(
        user.id,
        user.username,
        user.first_name
    )
    await update.message.reply_text(
        "StudyHub | 全球知识与技术资源平台\n\n"
        "Explore · Learn · Innovate\n\n"
        "请选择资源类别：",
        reply_markup=main_menu()
    )


async def handle_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "home":
        await query.edit_message_text(
            "StudyHub | 全球知识与技术资源平台\n\n"
            "请选择资源类别：",
            reply_markup=main_menu()
        )

    elif data.startswith("cat:"):
        key = data.split(":")[1]
        title, items = CATEGORIES[key]

        keyboard = [
            [InlineKeyboardButton(
                item, callback_data=f"item:{key}:{i}"
            )]
            for i, item in enumerate(items)
        ]

        keyboard.append([
            InlineKeyboardButton(
                "返回商城首页", callback_data="home"
            )
        ])

        await query.edit_message_text(
            f"{title}\n\n请选择具体资源：",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("item:"):
        _, key, index = data.split(":")
        title, items = CATEGORIES[key]
        item = items[int(index)]

        keyboard = []

        if key == "programming" and index == "0":
            product = PRODUCTS["SH0001"]

            text = (
                f"商品编号：SH0001\n\n"
                f"商品名称：{product['name']}\n\n"
                f"商品简介：{product['description']}\n\n"
                f"模拟售价：{product['price']} Stars\n"
                "文件格式：PDF\n"
                "交易模式：免费测试\n"
                "发货方式：自动发货"
            )

            keyboard.append([
                InlineKeyboardButton(
                    "模拟购买（不扣费）",
                    callback_data="buy:SH0001"
                )
            ])

        else:
            text = (
                f"资源名称：{item}\n\n"
                f"所属分类：{title}\n\n"
                "资料正在整理，暂未开放购买。"
            )

        keyboard.extend([
            [InlineKeyboardButton(
                "返回上一级", callback_data=f"cat:{key}"
            )],
            [InlineKeyboardButton(
                "返回商城首页", callback_data="home"
            )]
        ])

        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("buy:"):
        product_id = data.split(":")[1]
        product = PRODUCTS.get(product_id)

        if product is None:
            await query.message.reply_text("商品不存在。")
            return

        file_path = PRODUCT_DIR / product["file"]

        if not file_path.is_file():
            await query.message.reply_text(
                "商品文件暂不可用，请联系客服。"
            )
            return
        user = update.effective_user

        save_user(
            user.id,
            user.username,
            user.first_name
        )

        order_id = create_order(user.id, product_id)
        with file_path.open("rb") as document:
            await query.message.reply_document(
                document=document,
                filename=product["file"],
                caption=(
                    f"模拟购买成功！\n\n"
                    f"订单编号：{order_id}\n\n"
                    f"商品：{product['name']}\n"
                    "本次测试未扣除任何费用。\n\n"
                    "感谢使用 StudyHub！"
                )
            )

        update_order(order_id, "delivered")    
        print(f"Test delivery completed: {product_id}")

    else:
        await query.edit_message_text(
            "菜单已更新，请重新选择：",
            reply_markup=main_menu()
        )

init_db()
app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(handle_menu))

print("StudyHub Bot V4.0 is running...")

app.run_polling()