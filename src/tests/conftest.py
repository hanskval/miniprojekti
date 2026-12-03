import os

# Unit tests use an in-memory database so they never touch the real one
os.environ["DATABASE_URL"] = "sqlite://"
