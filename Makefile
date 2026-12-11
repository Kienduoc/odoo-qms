# Lệnh dùng hằng ngày. Cần: Docker, docker compose, git, python3.
DB      ?= qms
URL     ?= http://localhost:8069
ODOO_RUN = docker compose run --rm -T --entrypoint odoo odoo -c /etc/odoo/odoo.conf -d $(DB)
MODULES  = qms_nha_may

.PHONY: up fetch init update start seed test shots backup stop reset logs

## Dựng toàn bộ từ đầu: tải module OCA, tạo CSDL, cài module, bật tiếng Việt, chạy máy chủ
up: fetch init start

fetch:
	./scripts/fetch_addons.sh

init:
	docker compose up -d db
	@until docker compose exec -T db pg_isready -U odoo >/dev/null 2>&1; do sleep 1; done
	$(ODOO_RUN) -i $(MODULES) --load-language=vi_VN --stop-after-init

## Cập nhật module sau khi sửa mã hoặc bản dịch
update:
	$(ODOO_RUN) -u $(MODULES),mgmtsystem,mgmtsystem_action,mgmtsystem_nonconformity,mgmtsystem_audit,mgmtsystem_review,mgmtsystem_manual,mgmtsystem_quality,mgmtsystem_risk,document_page,document_knowledge,document_page_procedure,document_page_work_instruction,document_page_quality_manual --load-language=vi_VN --i18n-overwrite --stop-after-init

start:
	docker compose up -d odoo
	@until curl -fs $(URL)/web/login >/dev/null 2>&1; do sleep 2; done
	@echo "Odoo đã chạy tại $(URL)"

## Nạp dữ liệu mẫu của nhà máy giả lập (chỉ chạy một lần trên CSDL mới)
seed:
	python3 scripts/seed.py --url $(URL) --db $(DB)

## Kiểm thử nghiệm thu theo chuẩn đầu ra
test:
	python3 scripts/test_acceptance.py --url $(URL) --db $(DB)

## Chụp màn hình giao diện tiếng Việt vào docs/anh
shots:
	node scripts/screenshots.js $(URL) $(DB)

## Sao lưu CSDL và tệp đính kèm vào thư mục backups/
STAMP := $(shell date +%Y.%m.%d-%H%M)
backup:
	mkdir -p backups
	docker compose exec -T db pg_dump -U odoo -Fc $(DB) > backups/$(STAMP)-$(DB).dump
	docker compose run --rm -T --entrypoint tar odoo czf - -C /var/lib/odoo filestore/$(DB) > backups/$(STAMP)-$(DB)-filestore.tgz
	ls -lh backups

stop:
	docker compose stop

## XÓA SẠCH dữ liệu (CSDL và tệp đính kèm) để dựng lại từ đầu
reset:
	docker compose down -v

logs:
	docker compose logs -f --tail=100 odoo
