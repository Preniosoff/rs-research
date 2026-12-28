// The roots grow with the scroll; a label appears when they reach it, and stays.
{
  const page = document.querySelector(".page");
  const late = [...document.querySelectorAll(".tag, .p-ai")];
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  let asked = false, deepest = 0;
  const draw = () => {
    asked = false;
    const on = !still.matches;
    document.documentElement.classList.toggle("js", on);
    if (!on) return late.forEach((e) => e.classList.remove("later"));
    const s = Math.max(0, scrollY);
    // At the bottom of the page everything has grown, however short the window.
    const end = s + innerHeight >= document.documentElement.scrollHeight - 4;
    deepest = Math.max(deepest, end ? page.offsetHeight : s + innerHeight * 0.74);
    if (s < innerHeight * 1.5) page.style.setProperty("--s", s);
    page.style.setProperty("--front", deepest + "px");
    for (const e of late) e.classList.toggle("later", e.offsetTop > deepest);
  };
  const ask = () => { if (!asked) { asked = true; requestAnimationFrame(draw); } };
  addEventListener("scroll", ask, { passive: true });
  addEventListener("resize", () => { deepest = 0; ask(); });
  still.addEventListener("change", ask);
  draw();
}
