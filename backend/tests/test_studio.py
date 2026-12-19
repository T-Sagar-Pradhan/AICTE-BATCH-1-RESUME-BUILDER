def test_status_and_ai_auth(client):
    assert client.get("/api/studio/status").json()["status"] == "ready"
    assert client.post("/api/studio/ai-coach", json={"summary":"Learning Python","skills":["Python"],"role":"QA"}).status_code == 401


def test_partial_update_and_pdf(client, auth_headers):
    create=client.post("/api/resumes/",json={"title":"Initial","summary":"A < B & C","personal_details":{"name":"Example Candidate"},"skills":["Python"],"projects":[{"name":"Example","description":"Implemented a test"}]},headers=auth_headers)
    assert create.status_code==201,create.text
    rid=create.json()["id"]
    updated=client.put(f"/api/resumes/{rid}",json={"title":"Renamed"},headers=auth_headers)
    assert updated.status_code==200,updated.text
    assert updated.json()["skills"]==["Python"]
    assert updated.json()["summary"]=="A < B & C"
    for template in ["modern","ats_friendly","minimal"]:
        result=client.get(f"/api/resumes/{rid}/download",params={"template":template},headers=auth_headers)
        assert result.status_code==200,result.text
        assert result.content.startswith(b"%PDF")
    unwanted=client.post("/api/auth/register",json={"fullname":"Different Candidate","email":"isolation@example.com","password":"Password123"})
    assert unwanted.status_code==201,unwanted.text
    other={"Authorization":"Bearer "+unwanted.json()["access_token"]}
    assert client.get(f"/api/resumes/{rid}",headers=other).status_code==404
    assert client.put(f"/api/resumes/{rid}",json={"title":"No"},headers=other).status_code==404
    assert client.delete(f"/api/resumes/{rid}",headers=other).status_code==404
