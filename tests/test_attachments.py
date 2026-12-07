from pathlib import Path
import io

def test_attachment_full_cycle(client, create_task, local_file_storage_location):
    task_id = create_task("Task 1").id

    # Upload the file
    path = Path(__file__).parent / "testdata/attachment.txt"
    with open(path, "rb") as attachment:
        attachment_bytes = attachment.read()
        response = client.post(f'/api/v1/tasks/{task_id}/attachments', data={'file': (io.BytesIO(attachment_bytes), "attachment.txt")}, content_type='multipart/form-data')
        assert response.status_code == 200
        assert len(response.get_json()["data"]) > 0

        attachment_id = response.get_json()["data"][0]

    # Check if it is in the temporary dir
    test_path = Path(local_file_storage_location) / attachment_id
    assert test_path.is_file()

    # Check the GET task endpoint includes the attachment
    resp = client.get(f'/api/v1/tasks/{task_id}')
    assert resp.status_code == 200
    task = resp.get_json()["data"]
    assert len(task["attachments"]) > 0
    assert task["attachments"][0]["id"] == attachment_id

    # Test download
    resp = client.get(f'/api/v1/tasks/{task_id}/attachments/{attachment_id}/download')
    assert resp.status_code == 200
    assert resp.data == attachment_bytes

    # Test removal
    resp = client.delete(f'/api/v1/tasks/{task_id}/attachments/{attachment_id}')
    assert resp.status_code == 204

    # File removed from storage
    assert test_path.is_file() == False

    # Check the GET task endpoint does not include the attachment anymore
    resp = client.get(f'/api/v1/tasks/{task_id}')
    assert resp.status_code == 200
    task = resp.get_json()["data"]
    assert len(task["attachments"]) == 0