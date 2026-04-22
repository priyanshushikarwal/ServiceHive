from datetime import datetime


def mock_lead_capture(name: str, email: str, platform: str) -> dict:
    timestamp = datetime.now().isoformat()

    print(f"\n{'=' * 55}")
    print(f"  🎯  NEW LEAD CAPTURED")
    print(f"{'=' * 55}")
    print(f"  Name:      {name}")
    print(f"  Email:     {email}")
    print(f"  Platform:  {platform}")
    print(f"  Time:      {timestamp}")
    print(f"{'=' * 55}\n")

    return {
        "status": "success",
        "lead": {
            "name": name,
            "email": email,
            "platform": platform,
            "captured_at": timestamp,
        },
        "message": f"Lead successfully captured for {name} ({email})",
    }
