# Changelog

All notable changes to OrderHub Core are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-20

First release following the documented release process (`docs/release-process.md`)
with SemVer, git tags and GitHub Releases.

### Added

- **Configurable low-stock threshold** (issue #11): `Inventory(catalog, low_stock_threshold=20)`; the default remains 5. Regression test: `tests/test_inventory_threshold.py`.
- **Local development onboarding guide** (`docs/onboarding.md`, issue #4).
- **Order state machine documentation** (`docs/order-state-machine.md` and updates to `docs/module-orders.md`, issue #7): clarifies that paid orders must be refunded, never cancelled directly.
- **Runbook for orders stuck in `pending`** (`docs/runbooks/order-stuck-in-pending.md`, issue #16): decision tree, replay and release procedures.
- **CI on Python 3.12** in addition to 3.10 / 3.11 (issue #13).
- Regression suites for every fix below: `test_pricing_rounding.py`, `test_pricing_coupon_codes.py`, `test_pricing_shipping.py`, `test_catalog_slugs.py`, `test_inventory_concurrency.py`, `test_inventory_threshold.py`.

### Fixed

- **Pricing rounding** (issue #1): percentage discounts are now rounded with `ROUND_HALF_UP` to cents before being subtracted, so `subtotal - discount == payable` always holds (e.g. 33.33 × 15% → discount 5.00, payable 28.33).
- **Coupon code case sensitivity** (issue #9): codes are normalised with `strip().upper()` on registration and redemption, so `save15` and ` SAVE15 ` work for a coupon registered as `SAVE15`.
- **Inventory oversell race** (issue #2): `set_stock / reserve / release / commit / low_stock / snapshot` are guarded by a reentrant lock. Fixes the 2026-10-03 flash-sale incident that oversold SKU-1042 by 37 units (see `docs/notes/incident-2026-10-03.txt`).
- **Shipping fee excluded from total** (issue #12): `quote()["total"]` is now `to_money(payable + shipping_fee)`.
- **Empty slugs for non-ASCII names** (issue #5): `Product.slug` now folds accents via NFKD and falls back to `item-<sha1[:8]>` when no ASCII remains (e.g. `无线耳机` → `item-9b00e000`).

### Changed

- `docs/release-process.md` rewritten for the 1.x process (SemVer, release branches `release/vX.Y.Z`, annotated tags, rollback, release manager) — issue #10.
- `docs/module-catalog.md` and `docs/module-inventory.md` updated for the new slug rules and configurable threshold.

### Security

- No security fix in this release. Known open security issue: #8 (`Order.audit_entry()` still prints the plaintext customer email; masking per `SECURITY.md` is not implemented yet).

### Known issues (not fixed in 1.0.0)

- #3 coupon stacking: design in review (open PR "feat(pricing): support stacking multiple coupons")
- #6 CSV export of orders: draft PR only
- #8 audit log plaintext email: open, no PR yet
- #14 order timestamps use local time instead of UTC: fix open for review
- #17 coupon validity window (`valid_from` / `valid_until`) is not enforced by `apply_coupon()`

## [0.9.0] - 2026-09-30

### Added

- Initial public preview of the `orderhub` package: Catalog, Pricing, Inventory and Orders modules.
- In-memory `Catalog` with SKU validation, activation flag and keyword search.
- `PricingEngine` supporting percentage coupons and fixed-amount coupons with a minimum-subtotal threshold.
- `Inventory` with on-hand / reserved / available counters and low-stock reporting.
- `Order` with line items, totals and a strict status transition table.
- Demo CLI: `python -m orderhub.cli demo`.

### Known limitations (at 0.9.0, fixed in 1.0.0 unless noted)

- Pricing totals are not yet rounded consistently across all coupon paths (issue #1).
- Stock reservation is not concurrency-safe (issue #2).
- Product slugs are empty for names that contain no ASCII letters (issue #5).
- Coupon codes are matched case-sensitively (issue #9).
- `quote()["total"]` excludes the shipping fee (issue #12).
- Coupon validity windows are not enforced (issue #17, still open).
- Order timestamps use local time (issue #14, fix in review).
- Audit entries include the customer's plaintext email address (issue #8, open).

## [0.8.2] - 2026-07-18

### Fixed

- `Catalog.search` no longer raises `AttributeError` when a keyword is empty.
- `Order.transition` now records the previous status in `history`.

## [0.8.0] - 2026-06-02

### Added

- First internal release of the Pricing and Inventory modules.

[1.0.0]: https://github.com/jessehe1016/onyx-github-testbed/releases/tag/v1.0.0
[0.9.0]: https://github.com/jessehe1016/onyx-github-testbed/releases/tag/v0.9.0
