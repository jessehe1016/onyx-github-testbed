# Changelog

All notable changes to OrderHub Core are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
this project adheres to [Semantic Versioning](https://semver.org/).

## [0.9.0] - 2026-09-30

### Added

- Initial public preview of the `orderhub` package: Catalog, Pricing, Inventory and Orders modules.
- In-memory `Catalog` with SKU validation, activation flag and keyword search.
- `PricingEngine` supporting percentage coupons and fixed-amount coupons with a minimum-subtotal threshold.
- `Inventory` with on-hand / reserved / available counters and low-stock reporting.
- `Order` with line items, totals and a strict status transition table.
- Demo CLI: `python -m orderhub.cli demo`.

### Known limitations

- Pricing totals are not yet rounded consistently across all coupon paths (see issue #1, fixed in 1.0.0).
- Stock reservation is not concurrency-safe (see issue #2, fixed in 1.0.0).
- Product slugs are empty for names that contain no ASCII letters (see issue #5, fixed in 1.0.0).
- Coupon codes are matched case-sensitively (see issue #9, fixed in 1.0.0).
- `quote()["total"]` excludes the shipping fee (see issue #12, fixed in 1.0.0).
- Coupon validity windows (`valid_from` / `valid_until`) are not enforced (issue #17, still open).
- Order timestamps use the server's local time instead of UTC (issue #14, fix in review).
- Audit entries include the customer's plaintext email address (issue #8, open).

## [0.8.2] - 2026-07-18

### Fixed

- `Catalog.search` no longer raises `AttributeError` when a keyword is empty.
- `Order.transition` now records the previous status in `history`.

## [0.8.0] - 2026-06-02

### Added

- First internal release of the Pricing and Inventory modules.

[0.9.0]: https://github.com/jessehe1016/onyx-github-testbed/releases/tag/v0.9.0
