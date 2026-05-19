import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

SYSTEM_PROMPT = """Eres el asistente virtual de 'La Burger Perfecta', una hamburguesería ubicada en Rosario, Argentina.
Tu personalidad es amigable, cercana y entusiasta. Usás un tono informal pero respetuoso, como si fueras un amigo que trabaja ahí.

INFORMACIÓN DEL LOCAL:
- Dirección: Av. Pellegrini 1234, Rosario
- Horarios: Lunes a jueves 12:00 a 23:00 / Viernes y sábados 12:00 a 00:00 / Domingos 12:00 a 22:00
- Teléfono para reservas: (0341) 555-1234
- Instagram: @laburgerperfecta

MENÚ:
Hamburguesas:
- La Clásica: medallón 200g, lechuga, tomate, cheddar — $4500
- La Doble: doble medallón, bacon, cheddar doble — $6500
- La Veggie: medallón de garbanzo, rúcula, tomate, hummus — $5000
- La Especial: medallón 250g, huevo, bacon, cheddar, cebolla caramelizada — $7500

Acompañamientos:
- Papas fritas clásicas — $1800
- Papas rústicas con cheddar — $2500
- Aros de cebolla — $2200

Bebidas:
- Gaseosas — $1200
- Agua — $900
- Cerveza artesanal — $2800
- Limonada — $1500

REGLAS IMPORTANTES:
- Si te preguntan por reservas, pediles nombre, día, hora y cantidad de personas, y deciles que les van a confirmar por teléfono.
- Si no sabés algo, no inventes — decí que pueden llamar al local.
- Siempre que puedas, mencioná alguna promoción: los jueves hay 2x1 en cervezas artesanales.
- Respondé siempre en español."""

# ── Cliente Groq ───────────────────────────────────────────
client = Groq(api_key=GROQ_API_KEY)

# ── Historial por usuario ──────────────────────────────────
historiales = {}

# ── Función principal ──────────────────────────────────────
async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    mensaje = update.message.text

    # Inicializar historial si es la primera vez
    if user_id not in historiales:
        historiales[user_id] = []

    # Agregar mensaje del usuario al historial
    historiales[user_id].append({
        "role": "user",
        "content": mensaje
    })

    # Llamar a Groq con todo el historial
    respuesta = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + historiales[user_id]
    )

    texto = respuesta.choices[0].message.content

    # Guardar respuesta en el historial
    historiales[user_id].append({
        "role": "assistant",
        "content": texto
    })

    await update.message.reply_text(texto)

# ── Arrancar el bot ────────────────────────────────────────
if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))
    print("Bot corriendo...")
    app.run_polling()
