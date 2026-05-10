import httpx
import json

async def test_progress():
    url = "http://localhost:8000/api/users/progress"
    params = {"student_id": 10, "subject": "Toán học"}
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params)
            data = resp.json()
            with open("scratch/api_result.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print("Success: Results saved to scratch/api_result.json")
    except Exception as e:
        print(f"Error: {e}")





if __name__ == "__main__":
    import asyncio
    asyncio.run(test_progress())
