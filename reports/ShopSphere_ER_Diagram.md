
# ShopSphere – Entity Relationship Diagram

## 1. ER Diagram

The following diagram represents the database structure of ShopSphere, including its seven tables, primary keys, foreign keys and relationships.

![ShopSphere Entity Relationship Diagram](ShopSphere_ER_Diagram.png)

## 2. Database Relationships

1. Customers to Orders: One customer can place multiple orders.
2. Coupons to Orders: One coupon can be applied to multiple orders. Coupon selection is optional.
3. Orders to Order Items: One order contains one or more order items.
4. Products to Order Items: One product can appear in multiple order items.
5. Products to Inventory: Each product has one inventory record.

## 3. Normalization

### First Normal Form (1NF)
Each column contains atomic values, and each table has a primary key.

### Second Normal Form (2NF)
Every non-key attribute depends on the complete primary key. All tables use single-column primary keys.

### Third Normal Form (3NF)
Non-key attributes depend on the primary key and not on other non-key attributes. Separate tables reduce unnecessary duplication.

## 4. Table Justification

| Table | Purpose |
|---|---|
| Customers | Stores customer information |
| Products | Stores product details |
| Orders | Stores customer orders |
| Order Items | Stores products included in orders |
| Inventory | Tracks product stock |
| Coupons | Stores discount information |
| Holidays | Stores public holiday information |

## 5. Conclusion

The ShopSphere database uses seven related tables with primary keys, foreign keys, unique constraints and check constraints. Its normalized structure supports reliable order and inventory management.
