from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, Image
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import TableStyle, HRFlowable
from reportlab.pdfbase import pdfmetrics
from num2words import num2words
import datetime
import random
import qrcode

BOT_TOKEN = "YOUR_BOT_TOKEN"

def generate_transaction_no():
    now = datetime.datetime.now()
    date_part = now.strftime("%y%m%d")
    random_part = random.randint(1000000, 9999999)
    return f"{date_part}S{random_part}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send:\nAccount Name, Account Number, Agent Fee, Amount"
    )

async def generate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        name, acc_no, fee, amount = update.message.text.split(",")

        fee = float(fee.strip())
        amount = float(amount.strip())
        total = fee + amount

        now = datetime.datetime.now()
        date_str = now.strftime("%d-%m-%Y %H:%M:%S")
        transaction_no = generate_transaction_no()
        words = num2words(total, lang='en').title() + " Taka Only"

        # 🔥 QR DATA
        qr_data = f"""
        Transaction No: {transaction_no}
        Account Title: {name.strip()}
        Account No: {acc_no.strip()}
        Total Amount: TK {total:,.2f}
        Date: {date_str}
        """

        qr = qrcode.make(qr_data)
        qr_file = "qr.png"
        qr.save(qr_file)

        filename = "receipt.pdf"
        doc = SimpleDocTemplate(filename)
        elements = []

        # Header
        elements.append(Paragraph("<b>COMPANIGANJ AGENT BANKING OUTLET</b>", ParagraphStyle(name='center', alignment=1)))
        elements.append(Spacer(1, 0.2 * inch))

        # Transaction Info
        trans_data = [
            ["Transaction Date:", date_str],
            ["Transaction No:", transaction_no],
        ]
        elements.append(Table(trans_data, colWidths=[2.5*inch, 3*inch]))

        elements.append(Spacer(1, 0.2 * inch))
        elements.append(HRFlowable(width="100%"))
        elements.append(Spacer(1, 0.2 * inch))

        # Main Info
        main_data = [
            ["Account Title:", name.strip()],
            ["Account No:", acc_no.strip()],
            ["Agent Fee:", f"TK. {fee:,.2f}"],
            ["Amount:", f"TK. {amount:,.2f}"],
            ["Total Amount:", f"TK. {total:,.2f}"],
        ]

        main_table = Table(main_data, colWidths=[2.5*inch, 3*inch])
        main_table.setStyle(TableStyle([
            ('ALIGN',(1,2),(1,4),'RIGHT'),
        ]))
        elements.append(main_table)

        elements.append(Spacer(1, 0.3 * inch))
        elements.append(Paragraph(f"<b>Amount In Words :</b> {words}", ParagraphStyle(name='normal')))
        elements.append(Spacer(1, 0.3 * inch))

        # 🔥 QR IMAGE ADD
        elements.append(Paragraph("<b>Scan QR for Transaction Details</b>", ParagraphStyle(name='center', alignment=1)))
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Image(qr_file, width=2*inch, height=2*inch))

        elements.append(Spacer(1, 0.3 * inch))
        elements.append(HRFlowable(width="100%"))
        elements.append(Spacer(1, 0.2 * inch))

        elements.append(Paragraph(
            "DUPLICATE RECEIPT",
            ParagraphStyle(name='center', alignment=1)
        ))

        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Paragraph(
            "Please verify the amount before leaving the counter. "
            "Thank you for banking with BRAC Bank. "
            "For assistance call 0800 0016 221.",
            ParagraphStyle(name='small')
        ))

        doc.build(elements)

        await update.message.reply_document(open(filename, "rb"))

    except:
        await update.message.reply_text(
            "Format:\nName, AccountNo, 50, 19950"
        )

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, generate))

app.run_polling()
