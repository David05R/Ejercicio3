-- Crear tabla de productos
CREATE TABLE IF NOT EXISTS productos (
    id     SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    precio NUMERIC(10, 2) NOT NULL,
    stock  INTEGER NOT NULL DEFAULT 0
);

-- Insertar datos de prueba
INSERT INTO productos (nombre, precio, stock) VALUES
    ('Laptop Pro 15',    2499.99, 10),
    ('Monitor 4K 27"',    599.99, 25),
    ('Teclado Mecánico',   89.99, 50),
    ('Mouse Inalámbrico',  45.99, 80),
    ('Auriculares USB',   129.99, 30),
    ('Webcam HD 1080p',    79.99, 40),
    ('Hub USB-C 7 en 1',   49.99, 60),
    ('SSD 1TB NVMe',      109.99, 35);
