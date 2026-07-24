import time
import unittest
from datetime import datetime, timedelta

from app import app
import application.views as views
from flask_jwt_extended import create_access_token
from application.model import Category, CategoryUpdateRequest, Product, Role, User, db
from werkzeug.security import generate_password_hash


class FullApplicationFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        views.send_message = lambda *args, **kwargs: None

    def _auth_header(self, user_identity):
        with app.app_context():
            token = create_access_token(identity=user_identity)
        return {"Authorization": f"Bearer {token}"}

    def _ensure_user(self, username, email, role_id, active=True):
        user = User.query.filter_by(email=email).first()
        if user:
            return user
        user = User(
            username=username,
            email=email,
            password=generate_password_hash("pass123"),
            role_id=role_id,
            active=active,
        )
        db.session.add(user)
        db.session.commit()
        return user

    def _ensure_roles(self):
        for role_id, name in [
            ("admin", "admin"),
            ("manager", "manager"),
            ("normal_user", "normal_user"),
        ]:
            role = Role.query.filter_by(id=role_id).first()
            if not role:
                db.session.add(Role(id=role_id, name=name))
        db.session.commit()

    def test_end_to_end_functionality(self):
        suffix = str(int(time.time()))
        with app.app_context():
            self._ensure_roles()

            admin = User.query.filter_by(role_id="admin").first()
            if not admin:
                admin = self._ensure_user(
                    f"admin_{suffix}", f"admin_{suffix}@example.com", "admin"
                )
            manager = self._ensure_user(
                f"manager_{suffix}", f"manager_{suffix}@example.com", "manager", active=True
            )
            normal_user = self._ensure_user(
                f"user_{suffix}", f"user_{suffix}@example.com", "normal_user"
            )
            admin_identity = {
                "id": admin.id,
                "email": admin.email,
                "role_id": admin.role_id,
            }
            manager_identity = {
                "id": manager.id,
                "email": manager.email,
                "role_id": manager.role_id,
            }
            user_identity = {
                "id": normal_user.id,
                "email": normal_user.email,
                "role_id": normal_user.role_id,
            }
            admin_id = admin.id
            manager_id = manager.id
            normal_user_id = normal_user.id

        admin_h = self._auth_header(admin_identity)
        manager_h = self._auth_header(manager_identity)
        user_h = self._auth_header(user_identity)

        self.assertEqual(self.client.get("/").status_code, 200)

        reg_payload = {
            "username": f"reg_{suffix}",
            "email": f"reg_{suffix}@example.com",
            "password": "pass123",
            "role": "normal_user",
        }
        reg = self.client.post("/api/register", json=reg_payload)
        self.assertEqual(reg.status_code, 201)
        login = self.client.post("/api/login", json=reg_payload)
        self.assertEqual(login.status_code, 200)
        self.assertIn("access_token", login.get_json())

        self.assertNotEqual(
            self.client.get("/api/admin_info", headers=admin_h).status_code, 500
        )
        self.assertNotEqual(
            self.client.get("/api/all_managers", headers=admin_h).status_code, 500
        )
        self.assertNotEqual(
            self.client.get("/api/all_pending_managers", headers=admin_h).status_code, 500
        )
        self.assertNotEqual(
            self.client.get(f"/activate/manager/{manager_id}", headers=admin_h).status_code,
            500,
        )

        category_name = f"cat_{suffix}"
        category_data = {
            "category_name": category_name,
            "category_description": "test category",
            "category_tags": "grocery",
        }
        add_category = self.client.post(
            f"/api/add_category/{manager_id}",
            data=category_data,
            headers=manager_h,
            content_type="multipart/form-data",
        )
        self.assertEqual(add_category.status_code, 201)

        with app.app_context():
            category = Category.query.filter_by(
                c_name=category_name, c_manager_id=manager_id
            ).first()
            self.assertIsNotNone(category)
            c_id = category.c_id

        self.assertNotEqual(
            self.client.get("/api/categories_by_role", headers=admin_h).status_code, 500
        )
        self.assertEqual(self.client.get(f"/Approve_category/{c_id}/approve").status_code, 200)
        self.assertNotEqual(
            self.client.get("/api/all_categories", headers=admin_h).status_code, 500
        )
        self.assertEqual(self.client.get(f"/api/category_details/{c_id}").status_code, 200)

        update_category = self.client.put(
            f"/api/update_categories/{manager_id}/{c_id}",
            data={
                "category_name": f"{category_name}_updated",
                "category_description": "updated desc",
                "category_tags": "fresh",
            },
            headers=manager_h,
            content_type="multipart/form-data",
        )
        self.assertIn(update_category.status_code, (200, 204))

        req_update = self.client.post(
            f"/request_update_categories/{c_id}",
            data={
                "category_name": f"{category_name}_v2",
                "category_description": "v2 desc",
                "category_tags": "v2",
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(req_update.status_code, 200)
        show_updates = self.client.get("/show_cat_update_req")
        self.assertEqual(show_updates.status_code, 200)

        with app.app_context():
            pending = CategoryUpdateRequest.query.filter_by(category_id=c_id).first()
            self.assertIsNotNone(pending)
            pending_id = pending.id

        self.assertEqual(
            self.client.get(f"/temp_particular_cat_detail/{pending_id}").status_code, 200
        )
        self.assertEqual(
            self.client.get(f"/Approve_update_category/{pending_id}/{c_id}").status_code, 200
        )
        self.assertEqual(self.client.put(f"/delete_category_request/{c_id}").status_code, 200)
        self.assertEqual(self.client.get("/show_cat_delete_req").status_code, 200)
        self.assertEqual(
            self.client.post(
                f"/Denial_del_cat_and_send_mail/{c_id}", json={"msg": "not allowed"}
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(f"/Denial_reg/{c_id}", json={"msg": "invalid request"}).status_code,
            200,
        )
        self.assertEqual(self.client.get(f"/get_reg_denial_reason/{c_id}").status_code, 200)

        with app.app_context():
            category = Category.query.get(c_id)
            category.is_approved = True
            db.session.commit()
            category_name_current = category.c_name

        product_name = f"product_{suffix}"
        add_product = self.client.post(
            f"/api/add_product/{manager_id}/{category_name_current}",
            data={
                "product_name": product_name,
                "manufacture_date": datetime.now().strftime("%Y-%m-%d"),
                "expiry_date": (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d"),
                "rate": "10",
                "unit": "kg",
                "product_count": "5",
            },
            headers=manager_h,
            content_type="multipart/form-data",
        )
        self.assertEqual(add_product.status_code, 202)

        with app.app_context():
            product = Product.query.filter_by(p_name=product_name, category_id=c_id).first()
            self.assertIsNotNone(product)
            p_id = product.p_id

        self.assertEqual(self.client.get("/api/all_products_details").status_code, 200)
        self.assertEqual(
            self.client.get(f"/api/all_products_by_man/{manager_id}", headers=manager_h).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                f"/api/products_by_cat_details/{manager_id}/{category_name_current}",
                headers=manager_h,
            ).status_code,
            200,
        )
        self.assertEqual(self.client.get(f"/api/product_details/{p_id}").status_code, 200)
        self.assertEqual(
            self.client.put(
                f"/api/update_product/{manager_id}/{c_id}/{p_id}",
                data={
                    "product_name": f"{product_name}_updated",
                    "manufacture_date": datetime.now().strftime("%Y-%m-%d"),
                    "expiry_date": (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d"),
                    "rate": "12",
                    "unit": "kg",
                    "product_count": "8",
                },
                headers=manager_h,
                content_type="multipart/form-data",
            ).status_code,
            202,
        )
        self.assertEqual(
            self.client.get(
                f"/api/all_products_of_cat/{normal_user_id}/{category_name_current}",
                headers=user_h,
            ).status_code,
            200,
        )

        self.assertEqual(
            self.client.post(f"/add_to_cart/{normal_user_id}/{p_id}/1").status_code, 200
        )
        self.assertEqual(self.client.get(f"/cart_details/{normal_user_id}").status_code, 200)
        self.assertEqual(
            self.client.delete(f"/remove_from_cart/{normal_user_id}/{p_id}/1").status_code, 200
        )
        self.assertEqual(
            self.client.post(f"/add_to_cart/{normal_user_id}/{p_id}/1").status_code, 200
        )
        self.assertEqual(self.client.post(f"/purchase/{normal_user_id}").status_code, 200)
        self.assertNotEqual(
            self.client.get(f"/check_purchase_history/{normal_user_id}").status_code, 500
        )

        self.assertEqual(
            self.client.post("/searched_categories", json={"c_name": category_name_current}).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                f"/manager_searched_categories/{manager_id}", json={"c_name": category_name_current}
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.post("/searched_products", json={"p_name": f"{product_name}_updated"}).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(
                f"/manager_searched_products/{manager_id}",
                json={"p_name": f"{product_name}_updated"},
            ).status_code,
            200,
        )

        self.assertNotEqual(
            self.client.get(f"/managerwise_product_details_download_csv/{manager_id}").status_code,
            500,
        )
        self.assertNotEqual(
            self.client.get(
                f"/managerwise_categories_details_download_csv/{manager_id}"
            ).status_code,
            500,
        )
        self.assertNotEqual(
            self.client.get(f"/All_product_details_download_csv/{admin_id}").status_code, 500
        )
        self.assertNotEqual(
            self.client.get(f"/All_categories_details_download_csv/{admin_id}").status_code,
            500,
        )
        self.assertNotEqual(
            self.client.get(f"/All_managers_details_download_csv/{admin_id}").status_code,
            500,
        )
        self.assertNotEqual(
            self.client.get(f"/user_all_purchases_report_csv/{normal_user_id}").status_code,
            500,
        )

        self.assertIn(
            self.client.delete(f"/api/delete_product/{manager_id}/{c_id}/{p_id}", headers=manager_h).status_code,
            (202, 404),
        )
        self.assertIn(
            self.client.delete(f"/api/delete_category/{manager_id}/{c_id}", headers=manager_h).status_code,
            (200, 202, 204, 404),
        )


if __name__ == "__main__":
    unittest.main()
