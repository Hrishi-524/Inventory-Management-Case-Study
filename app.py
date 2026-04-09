from flask import Flask, request, jsonify
from datetime import datetime, timedelta
from sqlalchemy import func
from models import db, Product, Inventory, Warehouse, Supplier, ProductSupplier, Sales

app = Flask(__name__)

@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def get_low_stock_alerts(company_id):
    try:
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)

        recent_sales = db.session.query(
            Sales.product_id,
            func.sum(Sales.quantity).label('total_sold')
        ).filter(
            Sales.created_at >= thirty_days_ago
        ).group_by(Sales.product_id).subquery()

        results = db.session.query(
            Product.id,
            Product.name,
            Product.sku,
            Warehouse.id.label("warehouse_id"),
            Warehouse.name.label("warehouse_name"),
            Inventory.quantity,
            Product.low_stock_threshold,
            Supplier.id.label("supplier_id"),
            Supplier.name.label("supplier_name"),
            Supplier.contact_email,
            recent_sales.c.total_sold
        ).join(Inventory, Inventory.product_id == Product.id)\
         .join(Warehouse, Warehouse.id == Inventory.warehouse_id)\
         .join(ProductSupplier, ProductSupplier.product_id == Product.id)\
         .join(Supplier, Supplier.id == ProductSupplier.supplier_id)\
         .join(recent_sales, recent_sales.c.product_id == Product.id)\
         .filter(Warehouse.company_id == company_id)\
         .filter(Inventory.quantity < Product.low_stock_threshold)\
         .all()

        alerts = []

        for row in results:
            avg_daily_sales = row.total_sold / 30 if row.total_sold else 0

            if avg_daily_sales > 0:
                days_until_stockout = int(row.quantity / avg_daily_sales)
            else:
                days_until_stockout = None

            alerts.append({
                "product_id": row.id,
                "product_name": row.name,
                "sku": row.sku,
                "warehouse_id": row.warehouse_id,
                "warehouse_name": row.warehouse_name,
                "current_stock": row.quantity,
                "threshold": row.low_stock_threshold,
                "days_until_stockout": days_until_stockout,
                "supplier": {
                    "id": row.supplier_id,
                    "name": row.supplier_name,
                    "contact_email": row.contact_email
                }
            })

        return jsonify({
            "alerts": alerts,
            "total_alerts": len(alerts)
        }), 200

    except Exception as e:
        return jsonify({"error": "Internal server error", "details": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)