#!/usr/bin/env bash
# Tải mã OCA đúng commit ghim trong addons.lock vào thư mục addons/ (không commit addons/).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p addons
while read -r repo sha; do
  [ -z "$repo" ] && continue
  dir="addons/_src/$repo"
  if [ ! -d "$dir/.git" ]; then
    git init -q "$dir"
    git -C "$dir" remote add origin "https://github.com/OCA/$repo.git"
  fi
  git -C "$dir" fetch -q --depth 1 origin "$sha"
  git -C "$dir" checkout -q --force FETCH_HEAD
  echo "OCA/$repo @ ${sha:0:10}"
done < addons.lock
echo "Xong. addons_path trong container: /mnt/oca/management-system,/mnt/oca/knowledge,/mnt/custom"
# Chép bản dịch tiếng Việt (i18n_vi/<module>.po) đè lên vi.po của module OCA tương ứng.
for po in i18n_vi/*.po; do
  m=$(basename "$po" .po)
  dst=$(ls -d addons/_src/*/"$m" 2>/dev/null | head -1)
  [ -n "$dst" ] && mkdir -p "$dst/i18n" && cp "$po" "$dst/i18n/vi.po"
done
echo "Đã chép bản dịch tiếng Việt cho $(ls i18n_vi/*.po | wc -l) module"
