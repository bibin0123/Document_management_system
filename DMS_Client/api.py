# api.py

import requests
from config import API_BASE_URL


class APIClient:

    def __init__(self):
        self.base_url = API_BASE_URL

    # -----------------------------
    # GET
    # -----------------------------
    def get(self, endpoint, params=None):

        try:

            url = self.base_url + endpoint

            response = requests.get(
                url,
                params=params,
                timeout=30
            )

            return response.json()

        except Exception as e:

            return {
                "success": False,
                "message": str(e)
            }

    # -----------------------------
    # POST (JSON)
    # -----------------------------
    def post(self, endpoint, data=None):

        try:

            url = self.base_url + endpoint

            response = requests.post(
                url,
                json=data,
                timeout=30
            )

            return response.json()

        except Exception as e:

            return {
                "success": False,
                "message": str(e)
            }

    # -----------------------------
    # POST (Upload File)
    # -----------------------------
    def upload(self, endpoint, data, file_path):

        try:

            url = self.base_url + endpoint

            with open(file_path, "rb") as file:

                files = {
                    "file": file
                }

                response = requests.post(
                    url,
                    data=data,
                    files=files,
                    timeout=300
                )

            return response.json()

        except Exception as e:

            return {
                "success": False,
                "message": str(e)
            }

    # -----------------------------
    # PUT
    # -----------------------------
    def put(self, endpoint, data=None):

        try:

            url = self.base_url + endpoint

            response = requests.put(
                url,
                json=data,
                timeout=30
            )

            return response.json()

        except Exception as e:

            return {
                "success": False,
                "message": str(e)
            }

    # -----------------------------
    # DELETE
    # -----------------------------
    def delete(self, endpoint):

        try:

            url = self.base_url + endpoint

            response = requests.delete(
                url,
                timeout=30
            )

            return response.json()

        except Exception as e:

            return {
                "success": False,
                "message": str(e)
            }

    # -----------------------------
    # Database Methods
    # -----------------------------
    def get_db_config(self):
        return self.get("/database/config")

    def test_db_config(self, data):
        return self.post("/database/test", data)

    def save_db_config(self, data):
        return self.post("/database/config", data)

    def backup_database(self, schema_only=False):
        try:
            url = self.base_url + "/database/backup"
            params = {}
            if schema_only:
                params["schema_only"] = "true"
            response = requests.post(url, params=params, timeout=300)
            if response.status_code == 200:
                cd = response.headers.get("Content-Disposition", "")
                filename = "backup_schema.sql" if schema_only else "backup.sql"
                if "filename=" in cd:
                    filename = cd.split("filename=")[-1].strip('"')
                return {
                    "success": True,
                    "content": response.content,
                    "filename": filename
                }
            else:
                try:
                    return response.json()
                except:
                    return {
                        "success": False,
                        "message": f"Server error {response.status_code}"
                    }
        except Exception as e:
            return {
                "success": False,
                "message": str(e)
            }

    def import_database(self, file_path):
        try:
            url = self.base_url + "/database/import"
            with open(file_path, "rb") as f:
                files = {"file": f}
                response = requests.post(url, files=files, timeout=300)
            return response.json()
        except Exception as e:
            return {
                "success": False,
                "message": str(e)
            }

    def get_dashboard_stats(self):
        return self.get("/document/stats")




# Singleton instance
api = APIClient()