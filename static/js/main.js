document.addEventListener("DOMContentLoaded", () => {
  const mb = document.getElementById("menuBtn");
  if (mb) mb.onclick = () => document.getElementById("navLinks").classList.toggle("open");
  const pw2 = document.getElementById("pw2");
  if (pw2) pw2.form.addEventListener("submit", e => {
    if (pw2.value !== document.getElementById("pw").value) { e.preventDefault(); alert("Passwords do not match."); }
  });
  document.querySelectorAll("[data-confirm]").forEach(f => f.addEventListener("submit", e => { if (!confirm(f.dataset.confirm)) e.preventDefault(); }));
  const desc = document.getElementById("desc"), wc = document.getElementById("wc");
  if (desc) {
    const upd = () => wc.textContent = (desc.value.trim().split(/\s+/).filter(Boolean).length) + " words";
    desc.addEventListener("input", upd);
    document.getElementById("sampleBtn").onclick = () => {
      const f = document.getElementById("analyzeForm");
      f.title.value = "Work From Home Data Entry Internship"; f.company.value = ""; f.salary.value = "Earn 5000 per day";
      desc.value = "Urgent hiring! No experience needed, anyone can apply. Pay registration fee of Rs 999 to confirm your seat. Daily payment guaranteed.";
      f.requirements.value = "Contact on WhatsApp or email hrjobs@gmail.com with your bank account details."; upd();
    };
    document.getElementById("analyzeForm").addEventListener("submit", () => {
      const b = document.getElementById("submitBtn"); b.textContent = "Analysing..."; b.disabled = true;
    });
  }
});
