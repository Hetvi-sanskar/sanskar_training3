import frappe
from frappe.model.document import Document


class VirtualMovieCatalog(Document):
    RECORDS = {
        "MOVIE-001": {
            "name": "MOVIE-001",
            "movie_title": "The Example Film",
            "genre": "Drama",
            "release_year": 2025,
        }
    }

    def load_from_db(self):
        data = self.RECORDS.get(self.name)
        if not data:
            frappe.throw(f"Movie {self.name} was not found")
        super(Document, self).__init__(data)

    def db_insert(self, *args, **kwargs):
        frappe.throw("This demo Virtual DocType is read-only.")

    def db_update(self, *args, **kwargs):
        frappe.throw("This demo Virtual DocType is read-only.")

    def delete(self, *args, **kwargs):
        frappe.throw("This demo Virtual DocType is read-only.")

    @staticmethod
    def get_list(args):
        return [
            frappe._dict(row)
            for row in VirtualMovieCatalog.RECORDS.values()
        ]

    @staticmethod
    def get_count(args):
        return len(VirtualMovieCatalog.RECORDS)

    @staticmethod
    def get_stats(args):
        return {}