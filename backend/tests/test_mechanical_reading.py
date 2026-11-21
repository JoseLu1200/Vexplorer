import pymupdf
from fastapi.testclient import TestClient

from backend.app.ingesta.mechanical_review import SheetReading
from backend.app.main import create_app


def test_reads_selected_pdf_page_without_api_credentials(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    monkeypatch.setenv("VEXPLORER_ENV", "local")
    calls = []

    def read_preview(path, page_number, model):
        assert path.read_bytes().startswith(b"\x89PNG")
        calls.append((path.name, page_number, model))
        return SheetReading(tipo="conjunto", resumen="Vista lateral del conjunto.",
                            elementos=["Soporte"], datos_legibles=[], limitaciones=["Sin escala"])

    monkeypatch.setattr("backend.app.main.read_sheet", read_preview)
    with pymupdf.open() as pdf:
        for label in ("Portada", "Soporte"):
            pdf.new_page().insert_text((72, 72), label)
        content = pdf.tobytes()
    with TestClient(create_app(data_dir=tmp_path)) as client:
        upload = client.post("/api/v1/documents", files={"file": ("test.pdf", content, "application/pdf")})
        assert upload.status_code == 201
        document_id = upload.json()["data"]["document_id"]
        url = f"/api/v1/documents/{document_id}/pages"
        assert client.post(f"{url}/3/mechanical-reading").status_code == 404
        response = client.post(f"{url}/2/mechanical-reading")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["reading"]["elementos"] == ["Soporte"]
        assert data["document_id"] == document_id and data["page_number"] == 2
        assert data["provider"] == "codex-subscription"
        assert calls == [("page-0002.png", 2, "gpt-6.2-sol")]
