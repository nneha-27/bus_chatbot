from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import re

# -----------------------------
# Canned responses
# -----------------------------

RESPONSES = {
    "greeting": "Hello! 👋 How can I help you with NMMT services?",
    "fare": "To check fare details, please provide origin and destination.",
    "routes": "NMMT operates several major routes across Navi Mumbai.",
    "help": "You can ask about ticket fare, routes, timetable, live bus tracking, and more!",
    "thanks": "You're welcome! 😊 Anything else you want to know?",
    "goodbye": "Goodbye! 👋 Have a safe journey.",
    "fallback": "I didn't understand that. Try asking about fare, routes, timetable or live bus tracking."
}

# -----------------------------
# Mock live bus data
# -----------------------------

def mock_bus_info(bus_no):
    return {
        "bus_no": bus_no,
        "eta": 8,
        "lat": 19.033,
        "lng": 73.029
    }

# -----------------------------
# MAIN PAGE
# -----------------------------

def chat_page(request):
    return render(request, "chatbot/chat.html")

# -----------------------------
# CHATBOT API
# -----------------------------

@csrf_exempt  # Exempt CSRF for AJAX POST
def get_response(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    try:
        data = json.loads(request.body)
        msg = data.get("message", "").lower()
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    replies = []

    # Greeting
    if any(w in msg for w in ["hi", "hello", "hey"]):
        replies.append({"type": "text", "text": RESPONSES["greeting"]})
        replies.append({"type": "quick", "options": ["Live Bus", "Routes", "Fare", "Timetable"]})
        return JsonResponse({"messages": replies})

    # Fare
    if any(w in msg for w in ["fare", "ticket", "price"]):
        replies.append({"type": "text", "text": RESPONSES["fare"]})
        replies.append({"type": "quick", "options": ["Fare between stops", "Monthly pass", "Back"]})
        return JsonResponse({"messages": replies})

    # Routes
    if "route" in msg:
        replies.append({"type": "card", "title": "Route 501B", "items": [
            "Vashi Depot → Koparkhairane → Ghansoli → Airoli"
        ]})
        replies.append({"type": "text", "text": RESPONSES["routes"]})
        return JsonResponse({"messages": replies})

    # Timetable
    if any(w in msg for w in ["timetable", "schedule", "time"]):
        replies.append({
            "type": "card",
            "title": "Bus 301A Timetable",
            "items": ["First Bus: 6:00 AM", "Last Bus: 10:30 PM"]
        })
        return JsonResponse({"messages": replies})

    # Live bus tracking
    if any(w in msg for w in ["live", "track", "real", "location"]):
        m = re.search(r"\d+", msg)
        bus_no = m.group(0) if m else "123"

        info = mock_bus_info(bus_no)
        replies.append({"type": "text", "text": f"Bus {info['bus_no']} ETA: {info['eta']} mins"})
        replies.append({"type": "map", "lat": info["lat"], "lng": info["lng"]})
        return JsonResponse({"messages": replies})

    # Help
    if "help" in msg:
        replies.append({"type": "text", "text": RESPONSES["help"]})
        return JsonResponse({"messages": replies})

    # Thanks
    if any(w in msg for w in ["thanks", "thank you", "thx"]):
        replies.append({"type": "text", "text": RESPONSES["thanks"]})
        replies.append({"type": "quick", "options": ["Live Bus", "Routes", "Fare", "Timetable", "Help"]})
        return JsonResponse({"messages": replies})

    # Goodbye
    if any(w in msg for w in ["bye", "goodbye", "see you"]):
        replies.append({"type": "text", "text": RESPONSES["goodbye"]})
        return JsonResponse({"messages": replies})

    # Fallback
    replies.append({"type": "text", "text": RESPONSES["fallback"]})
    replies.append({"type": "quick", "options": ["Fare", "Timetable", "Live Bus", "Routes"]})
    return JsonResponse({"messages": replies})
