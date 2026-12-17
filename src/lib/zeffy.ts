/** Zeffy's own address for a form that opens inside another page. */
export function embedUrl(form: string) {
  const url = new URL(form);
  // The embedded form has no language in its address.
  url.pathname = `/embed${url.pathname.replace(/^\/[a-z]{2}-[A-Z]{2}\//, "/")}`;
  url.searchParams.set("modal", "true");
  return url.href;
}
