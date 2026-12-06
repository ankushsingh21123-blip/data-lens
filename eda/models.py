import json
from django.db import models

class Dataset(models.Model):
    name = models.CharField(max_length=120)
    columns = models.TextField()          # JSON list of column names
    rows = models.TextField()             # JSON list of row lists (strings)
    created_at = models.DateTimeField(auto_now_add=True)

    def col_names(self):
        return json.loads(self.columns)

    def row_lists(self):
        return json.loads(self.rows)

    def column_values(self, name):
        names = self.col_names()
        if name not in names:
            return None
        i = names.index(name)
        return [r[i] for r in self.row_lists()]
