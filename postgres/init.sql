-- USERS TABLE
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);

-- PRODUCTS TABLE
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT
);

-- SAMPLE USERS
INSERT INTO users (username, password) VALUES
('admin', 'admin123'),
('alice', 'password1'),
('bob', 'password2');

-- SAMPLE PRODUCTS
INSERT INTO products (name, description) VALUES
('Laptop', 'High performance laptop'),
('Phone', 'Latest smartphone'),
('Tablet', '10 inch screen tablet');