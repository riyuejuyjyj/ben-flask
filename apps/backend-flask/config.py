class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///app.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ACCESS_SECRET = "vben_admin_access_secret"
    REFRESH_SECRET = "vben_admin_refresh_secret"
    PROPAGATE_EXCEPTIONS = True