from caseflow import create_app
from tempfile import TemporaryDirectory
from pathlib import Path
from collections import Counter

documents = [
    ("Client: Alex Example\nIncident date: 2026-01-12",
     [("client", "Alex Example"), ("incident_date", "2026-01-12")]),
    ("Amount: $1200\nTreatment: Physical therapy",
     [("amount", "$1200"), ("treatment", "Physical therapy")]),
    ("Client: Taylor Example\nAmount: $2,500.00",
     [("client", "Taylor Example"), ("amount", "$2,500.00")]),
    ("Incident date: 2026-03-15\nTreatment: Emergency care",
     [("incident_date", "2026-03-15"), ("treatment", "Emergency care")]),
    ("CLIENT: Morgan Example\nAMOUNT: $750",
     [("client", "Morgan Example"), ("amount", "$750")]),
    ("Client: Jamie Example\nTreatment: Follow-up visit",
     [("client", "Jamie Example"), ("treatment", "Follow-up visit")]),
    ("Incident date: 2026-05-20\nAmount: $450",
     [("incident_date", "2026-05-20"), ("amount", "$450")]),
    ("Treatment: Diagnostic imaging\nAmount: $3200",
     [("treatment", "Diagnostic imaging"), ("amount", "$3200")]),
    ("Client: Casey Example\nIncident date: 2026-07-10",
     [("client", "Casey Example"), ("incident_date", "2026-07-10")]),
    ("Client: Riley Example\nTreatment: Initial consultation",
     [("client", "Riley Example"), ("treatment", "Initial consultation")])
]

with TemporaryDirectory() as tmp:
    app = create_app({
        "TESTING": True,
        "DATABASE": str(Path(tmp) / "db.sqlite"),
        "UPLOAD_DIR": str(Path(tmp) / "files")
    })
    client = app.test_client()
    headers = {"X-Actor": "benchmark", "X-Role": "intake"}
    correct = total = unexpected = 0

    for i, (source, expected) in enumerate(documents, 1):
        matter = client.post("/api/matters",
            json={"client": f"Synthetic Test {i}"},
            headers=headers)
        assert matter.status_code == 201, matter.get_json()
        mid = matter.json["id"]

        response = client.post(
            f"/api/matters/{mid}/sources",
            json={"filename": f"test_{i}.txt", "text": source},
            headers=headers
        )
        assert response.status_code == 201, response.get_json()

        actual = Counter(
            (c["field"], c["value"])
            for c in response.json["candidates"]
        )
        matched = sum((actual & Counter(expected)).values())
        correct += matched
        total += len(expected)
        unexpected += sum((actual - Counter(expected)).values())
        print(f"Document {i}: {matched}/{len(expected)} correct")

    print(f"Documents tested: {len(documents)}")
    print(f"Correct fields: {correct}/{total}")
    print(f"Exact-match recall: {correct / total * 100:.2f}%")
    print(f"Unexpected candidates: {unexpected}")
