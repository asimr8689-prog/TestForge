// Minimal client-side touch: nothing functionally required for the server-rendered
// flows, but present so the demo app has a real static JS asset and a place to
// extend client-side behaviour (e.g. instant search) without complicating the
// backend used for automation tests.
document.addEventListener("DOMContentLoaded", () => {
    console.log("TestForge Shop demo app loaded");
});
