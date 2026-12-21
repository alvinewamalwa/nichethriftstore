"""Shop routes for the Niche Thrift Store."""

from pathlib import Path
import secrets

from flask import (
    Blueprint,
    abort,
    current_app,
    render_template,
    request,
    send_from_directory,
    url_for,
)

from ..db import get_db
from ..order_services import expire_reservations

bp = Blueprint("shop", __name__)

S3_PUBLIC_BASE_URL = (
    "https://nichethriftstore-product-images-365926449695"
    ".s3.eu-north-1.amazonaws.com"
)


def attach_product_images(product):
    """Attach ordered gallery image URLs to a product."""
    if product is None:
        return None

    product = dict(product)
    rows = get_db().execute(
        """
        SELECT id, storage_key
        FROM product_images
        WHERE product_id = ?
        ORDER BY display_order ASC, id ASC
        """,
        (product["id"],),
    ).fetchall()

    images = []

    for row in rows:
        key = row["storage_key"]

        if key.startswith("local:"):
            image_url = url_for(
                "shop.product_image",
                filename=key.removeprefix("local:")
            )
        else:
            image_url = f"{S3_PUBLIC_BASE_URL}/{key.lstrip('/')}"

        images.append({"id": row["id"], "url": image_url})

    # Keep older products with a single local image working.
    if not images and product.get("image_filename"):
        images.append({
            "url": url_for(
                "shop.product_image",
                filename=product["image_filename"]
            )
        })

    product["images"] = images
    return product


def get_public_product(slug):
    """Return a product that is allowed to appear in the public shop."""

    db = get_db()
    expire_reservations(db)

    product = db.execute(
        """
        SELECT id, slug, name, description, price, size,
               item_condition, status, image_filename
        FROM products
        WHERE slug = ?
          AND status IN ('available', 'reserved', 'sold')
        """,
        (slug,),
    ).fetchone()

    return attach_product_images(product)


@bp.get("/")
def index():
    """Display and search publicly visible products."""

    db = get_db()
    expire_reservations(db)

    search_query = request.args.get("q", "").strip()[:100]
    terms = search_query.lower().split()

    available_only = "available" in terms
    terms = [term for term in terms if term != "available"]

    conditions = ["status IN ('available', 'reserved', 'sold')"]
    parameters = []

    if available_only:
        conditions.append("status = 'available'")

    searchable_fields = (
        "name",
        "description",
        "size",
        "item_condition",
    )

    for term in terms:
        conditions.append(
            "(" + " OR ".join(
                f"LOWER(COALESCE({field}, '')) LIKE ?"
                for field in searchable_fields
            ) + ")"
        )
        pattern = f"%{term}%"
        parameters.extend([pattern] * len(searchable_fields))

    sql = f"""
        SELECT id, slug, name, description, price, size,
               item_condition, status, image_filename
        FROM products
        WHERE {" AND ".join(conditions)}
        ORDER BY
            COALESCE(source_posted_at, created_at) DESC,
            id DESC
    """

    products = db.execute(sql, parameters).fetchall()

    products = [
        attach_product_images(product)
        for product in products
    ]

    return render_template(
        "shop/index.html",
        products=products,
        search_query=search_query,
        available_only=available_only,
    )


@bp.get("/products/<slug>")
def product_detail(slug):
    """Display a public product, including reserved and sold items."""

    product = get_public_product(slug)

    if product is None:
        abort(404)

    return render_template(
        "shop/product_detail.html",
        product=product,
        errors=[],
        form_data={},
    )


@bp.post("/products/<slug>/order")
def create_order(slug):
    """Create an order request without reserving the product."""

    db = get_db()
    expire_reservations(db)

    product = db.execute(
        """
        SELECT id, slug, name, description, price, size,
               item_condition, status, image_filename
        FROM products
        WHERE slug = ?
          AND status = 'available'
        """,
        (slug,),
    ).fetchone()

    if product is None:
        abort(404)

    product = attach_product_images(product)

    form_data = {
        "customer_name": request.form.get(
            "customer_name", ""
        ).strip(),
        "contact": request.form.get(
            "contact", ""
        ).strip(),
        "courier_name": request.form.get(
            "courier_name", ""
        ).strip(),
        "courier_office": request.form.get(
            "courier_office", ""
        ).strip(),
        "note": request.form.get(
            "note", ""
        ).strip(),
    }

    errors = []

    if not form_data["customer_name"]:
        errors.append("Please enter your name.")
    elif len(form_data["customer_name"]) > 100:
        errors.append("Your name must be 100 characters or fewer.")

    if not form_data["contact"]:
        errors.append("Please enter your phone or WhatsApp number.")
    elif len(form_data["contact"]) > 40:
        errors.append("Your contact must be 40 characters or fewer.")

    if not form_data["courier_name"]:
        errors.append("Please enter your preferred courier.")
    elif len(form_data["courier_name"]) > 100:
        errors.append("The courier name must be 100 characters or fewer.")

    if not form_data["courier_office"]:
        errors.append(
            "Please enter your preferred courier collection office."
        )
    elif len(form_data["courier_office"]) > 150:
        errors.append(
            "The courier office must be 150 characters or fewer."
        )

    if len(form_data["note"]) > 1000:
        errors.append("Your note must be 1,000 characters or fewer.")

    if errors:
        return (
            render_template(
                "shop/product_detail.html",
                product=product,
                errors=errors,
                form_data=form_data,
            ),
            400,
        )

    public_ref = f"NTS-{secrets.token_hex(4).upper()}"

    try:
        cursor = db.execute(
            """
            INSERT INTO orders (
                public_ref,
                customer_name,
                contact,
                courier_name,
                courier_office,
                note,
                status,
                total
            )
            VALUES (?, ?, ?, ?, ?, ?, 'new', ?)
            """,
            (
                public_ref,
                form_data["customer_name"],
                form_data["contact"],
                form_data["courier_name"],
                form_data["courier_office"],
                form_data["note"],
                product["price"],
            ),
        )

        order_id = cursor.lastrowid

        db.execute(
            """
            INSERT INTO order_items (
                order_id,
                product_id,
                product_name,
                unit_price
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                order_id,
                product["id"],
                product["name"],
                product["price"],
            ),
        )

        # A customer request must never reserve the product automatically.
        db.commit()

    except Exception:
        db.rollback()

        current_app.logger.exception(
            "Could not create customer order request."
        )

        return (
            render_template(
                "shop/product_detail.html",
                product=product,
                errors=[
                    "We could not submit your request. Please try again."
                ],
                form_data=form_data,
            ),
            500,
        )

    return render_template(
        "shop/order_success.html",
        public_ref=public_ref,
        product_name=product["name"],
    )


@bp.get("/product-images/<filename>")
def product_image(filename):
    """Serve images belonging to publicly visible products."""

    if filename != Path(filename).name or filename in {".", ".."}:
        abort(404)

    db = get_db()
    expire_reservations(db)

    product = db.execute(
        """
        SELECT 1
        FROM products
        WHERE image_filename = ?
          AND status IN ('available', 'reserved', 'sold')
        """,
        (filename,),
    ).fetchone()

    if product is None:
        abort(404)

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        filename,
    )