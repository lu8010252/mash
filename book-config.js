/* 苏教版四年级数学 · 教材页图配置
 * 约定：pages/{up|dn}/P###.jpg，编号 = 教材印刷页码（从 1 起，1:1 对齐）
 *
 * 页数依据（按 PDF 页脚逐页核对，全部一致）：
 *   上册 正文印刷页 1–114  → PDF 第 9–122 页（index 8–121）
 *   下册 正文印刷页 1–120  → PDF 第 4–123 页（index 3–122）
 * 注：需求原文给出的 102/101 与实书不符（实书页脚止于 114/120，
 *     其后为附页、后记、封底，未收录），此处按实书页数定义。
 *
 * 页图规格：长边 2200px、JPEG 质量 80（平板清晰优先，手机共用同图由浏览器下采样）。
 *   实测：上册 26.1MB / 下册 26.5MB，两册 52.5MB。
 */
const BOOK_MAX = { up: 114, down: 120 };

const PAGE_LONG_SIDE = 2200;
const JPEG_QUALITY = 80;

const PAGES_ROOT = "pages";

const BOOK_NAME = {
  up: "四年级上册",
  dn: "四年级下册",
};

/** 取某册某印刷页的图片路径，例如 pageSrc("up", 12) -> "pages/up/P012.jpg" */
function pageSrc(book, page) {
  if (!BOOK_MAX[book]) throw new Error(`unknown book: ${book}`);
  if (!Number.isInteger(page) || page < 1 || page > BOOK_MAX[book]) {
    throw new Error(`page out of range: ${book} ${page}`);
  }
  return `${PAGES_ROOT}/${book}/P${String(page).padStart(3, "0")}.jpg`;
}

if (typeof window !== "undefined") {
  window.BOOK_MAX = BOOK_MAX;
  window.PAGE_LONG_SIDE = PAGE_LONG_SIDE;
  window.JPEG_QUALITY = JPEG_QUALITY;
  window.PAGES_ROOT = PAGES_ROOT;
  window.BOOK_NAME = BOOK_NAME;
  window.pageSrc = pageSrc;
}