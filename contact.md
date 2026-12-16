---
title: Contact
permalink: /contact/
---

<section class="hero" style="padding: 70px 0 50px;">
  <div class="wrap">
    <p class="eyebrow">Contact</p>
    <h1>Let's talk</h1>
    <p class="tagline">Booking a performance or workshop, or just saying hello? This goes straight to {{ site.author }}.</p>
  </div>
</section>
<div class="bulb-strip" aria-hidden="true"></div>

<section class="section">
  <div class="wrap">
    <div style="max-width: 62ch;">
      <p class="eyebrow">Message</p>
      <h2 class="mt-0">Send a message</h2>

      <!--
        This form uses Formspree (formspree.io) — a free service that emails
        form submissions to you without needing a server, which works well
        with a static GitHub Pages site.

        Setup:
        1. Create a free account at https://formspree.io
        2. Create a new form and copy its endpoint (looks like
           https://formspree.io/f/xxxxabcd)
        3. Replace YOUR_FORM_ID below with that ID.
        Until you do this, the form will not actually send anywhere.
      -->
      <form action="https://formspree.io/f/xkjbbdnk" method="POST">
        <div class="form-field">
          <label for="name">Name</label>
          <input type="text" id="name" name="name" required>
        </div>
        <div class="form-field">
          <label for="email">Email</label>
          <input type="email" id="email" name="_replyto" required>
        </div>
        <div class="form-field">
          <label for="reason">What's this about?</label>
          <select id="reason" name="reason" required>
            <option value="" disabled selected>Choose one</option>
            <option>Booking a performance (Dealbreaker, short story, comedy)</option>
            <option>Booking a storytelling workshop</option>
            <option>Solo show script review</option>
            <option>Press/media</option>
            <option>Something else!</option>
          </select>
        </div>
        <div class="form-field">
          <label for="message">Message</label>
          <textarea id="message" name="message" rows="6" required></textarea>
        </div>
        <button type="submit" class="btn btn--solid">Send message</button>
      </form>
    </div>
  </div>
</section>
