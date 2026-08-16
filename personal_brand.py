import bootstrap_paths  # noqa: F401 (dodaje ścieżki do przeniesionych modułów)
import db
import json
import content_library
from datetime import datetime

def _calculate_post_quality(draft_text: str, hashtags: list) -> float:
    """Ocena jakości posta."""
    score = 0.0
    if len(draft_text) > 500:
        score += 40.0
    elif len(draft_text) > 100:
        score += 20.0
        
    if hashtags and len(hashtags) > 0:
        score += 30.0
        
    # Bonus za merytorykę (prosty heurystyk)
    if any(word in draft_text.lower() for word in ["problem", "rozwiązanie", "wniosek", "wynik"]):
        score += 30.0
        
    return min(score, 100.0)

def generate_post_draft(topic: str, tone: str = "AUTORYTATYWNY", content_ids: list[str] = None) -> dict:
    """Tworzy szkic posta."""
    content_snippets = []
    if content_ids:
        for cid in content_ids:
            item = content_library.get_content(cid)
            if item:
                content_snippets.append(item.get("description", ""))
                content_library.increment_usage(cid)
                
    # Prosta generacja treści (w docelowej wersji użyłoby AI)
    draft_text = f"Temat: {topic}\n\n"
    if content_snippets:
        draft_text += "Na podstawie moich doświadczeń:\n" + "\n".join(content_snippets)
    else:
        draft_text += "Dzielę się dzisiaj spostrzeżeniami na temat branży..."
        
    hashtags = ["#career", "#expertise"]
    if topic:
        hashtags.append(f"#{topic.lower().replace(' ', '')}")
        
    quality_score = _calculate_post_quality(draft_text, hashtags)
    
    post_id = f"POST-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    
    post_data = {
        "post_id": post_id,
        "content_id": ",".join(content_ids) if content_ids else None,
        "post_type": "insight",
        "draft": draft_text,
        "tone": tone,
        "target_audience": "Professionals",
        "hashtags": json.dumps(hashtags),
        "status": "DRAFT",
        "quality_score": quality_score,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    # Walidacja Quality Gate
    if len(draft_text) < 100 or not hashtags:
        return {"error": "Draft too short or missing hashtags", "status": "REJECTED"}
        
    query = '''INSERT INTO personal_brand_posts 
               (post_id, content_id, post_type, draft, tone, target_audience, hashtags, status, quality_score, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
    params = (
        post_data["post_id"], post_data["content_id"], post_data["post_type"],
        post_data["draft"], post_data["tone"], post_data["target_audience"],
        post_data["hashtags"], post_data["status"], post_data["quality_score"],
        post_data["created_at"], post_data["updated_at"]
    )
    
    if db.execute_query(query, params):
        return post_data
    return {"error": "Database error", "status": "FAILED"}

def plan_publication(post_id: str, date: str, channel: str = "LinkedIn") -> bool:
    """Planuje publikację."""
    query = "INSERT INTO publication_calendar (post_id, scheduled_date, channel, status) VALUES (?, ?, ?, ?)"
    params = (post_id, date, channel, "PLANNED")
    return db.execute_query(query, params)

def generate_comment_draft(contact_id: str, activity_text: str) -> dict:
    """Tworzy propozycję komentarza."""
    if len(activity_text) < 50:
        return {"error": "Activity too short to comment meaningfully", "status": "SKIP"}
        
    contact = db.fetch_one("SELECT * FROM network_contacts WHERE contact_id = ?", (contact_id,))
    name = contact['name'] if contact else "Network Member"
    
    draft = f"Cześć {name}, bardzo ciekawy wpis! Szczególnie zainteresował mnie wątek dotyczący {activity_text[:50]}... "
    draft += "Z mojego doświadczenia wynika, że kluczowe jest tutaj podejście proaktywne. Dzięki za podzielenie się!"
    
    if len(draft) < 80:
        return {"error": "Generated comment too short (WEAK)", "status": "WEAK"}
        
    return {
        "contact_id": contact_id,
        "draft": draft,
        "status": "DRAFT",
        "quality_score": 75.0
    }

def list_planned_posts() -> list[dict]:
    """Listuje zaplanowane posty z dołączoną treścią."""
    query = '''SELECT pc.*, pbp.draft, pbp.tone, pbp.hashtags 
               FROM publication_calendar pc
               JOIN personal_brand_posts pbp ON pc.post_id = pbp.post_id
               WHERE pc.status = 'PLANNED'
               ORDER BY pc.scheduled_date ASC'''
    return db.fetch_all(query)
