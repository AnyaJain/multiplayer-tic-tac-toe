
CREATE TABLE IF NOT EXISTS users (
    uid        VARCHAR(50)  PRIMARY KEY,
    name       VARCHAR(100),
    elo_rating INT          DEFAULT 1200,
    is_online  BOOLEAN      DEFAULT FALSE
);