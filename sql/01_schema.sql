
DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS channel_cac;
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, signup_date TEXT NOT NULL, channel TEXT, city TEXT);
CREATE TABLE products  (product_id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL);
CREATE TABLE orders    (order_id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(customer_id),
                        order_date TEXT NOT NULL, payment_method TEXT, status TEXT CHECK(status IN ('Delivered','Cancelled','Returned')));
CREATE TABLE order_items (item_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders(order_id),
                        product_id INTEGER REFERENCES products(product_id), qty INTEGER, unit_price REAL, discount REAL);
CREATE TABLE channel_cac (channel TEXT PRIMARY KEY, cac REAL);
CREATE INDEX ix_o_cust ON orders(customer_id); CREATE INDEX ix_o_date ON orders(order_date);
CREATE INDEX ix_i_order ON order_items(order_id); CREATE INDEX ix_i_prod ON order_items(product_id);
