Upgrade Notes: 0.8.x to 0.9.0
=============================

This document lists the breaking and behavioural changes introduced in
OrderHub 0.9.0. It is kept in reStructuredText because it was migrated from
the legacy internal wiki.

Catalog
-------

* ``Product.sku`` is now normalised to upper case on creation. Code that
  stored lower-case SKUs in dictionaries must call ``sku.upper()``.
* ``Catalog.add`` raises ``CatalogError`` for duplicate SKUs instead of
  silently overwriting the existing product.

Pricing
-------

* ``PricingEngine.apply_coupon`` now returns a tuple ``(discount, payable)``
  instead of only the discount amount.
* Coupon codes are still case-sensitive in 0.9.0 (tracked as issue #9).

Inventory
---------

* ``Inventory.commit`` now validates ``on_hand`` as well as ``reserved``.
* ``low_stock`` threshold is fixed at 5 (tracked as issue #11).

Orders
------

* ``Order.transition`` validates the transition table and raises
  ``OrderError`` for illegal moves such as ``pending -> shipped``.
* ``Order.cancel`` is only allowed while the order is ``pending``.

Deprecated APIs
---------------

* ``orderhub.legacy_csv.export_orders`` was removed in 0.9.0. Use
  ``Order.to_dict()`` and serialise it yourself until the CSV export feature
  (issue #6) is merged.
