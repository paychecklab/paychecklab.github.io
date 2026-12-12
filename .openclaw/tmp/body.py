body = (
    "<main>\n"
    "<h2>%s hourly take-home</h2>\n" % n +
    "<h1>%s salary calculator: hourly to take-home</h1>\n" % n +
    "<p class=\"lead\">Pick an hourly rate, get the annual and monthly figure and what actually lands "
    "after federal tax, FICA and %s state tax in 2026.</p>\n" % n +
    "<p>" + state_intro(slug, s) + "</p>\n" +
    "<div class=\"quickcalc\">\n"
    "  <label for=\"qc-pay\">Hourly rate</label>\n"
    "  <div class=\"qc-row\">\n"
    "    <span class=\"qc-cur\">$</span>\n"
    "    <input id=\"qc-pay\" type=\"number\" inputmode=\"decimal\" step=\"0.25\" min=\"0\" value=\"20\" aria-label=\"Hourly rate\">\n"
    "    <label for=\"qc-hours\" class=\"qc-suffix\">per hour,</label>\n"
    "    <input id=\"qc-hours\" type=\"number\" inputmode=\"numeric\" step=\"1\" min=\"1\" max=\"80\" value=\"40\" aria-label=\"Hours per week\">\n"
    "    <span class=\"qc-suffix\">hours a week</span>\n"
    "  </div>\n"
    "  <a class=\"cta\" href=\"#grid\"><strong>See every rate</strong></a>\n"
    "  <p class=\"qc-out\"><strong id=\"qc-net\">-</strong> a year take-home &middot; "
    "<strong id=\"qc-month\">-</strong> a month</p>\n"
    "</div>\n" +
    "<script type=\"application/json\" id=\"qc-data\">" + qc + "</script>\n" +
    "<h2 class=\"reveal\" id=\"grid\">Take-home by rate and hours</h2>\n"
    "<p>%s</p>\n" % tax_note +
    "<p>" + state_tax_explainer(slug, s) + "</p>\n" +
    "<div class=\"tablewrap\">\n"
    "<table class=\"data\">\n"
    "<thead><tr><th>Hours</th>" + thead + "</tr></thead>\n"
    "<tbody>\n" + "\n".join(rows) + "\n</tbody>\n</table>\n</div>\n"
    "<h2 class=\"reveal\">Hourly or salaried: which pays more?</h2>\n"
    "<p>Annualising hourly work is 52 weeks x paid hours, not 12 months of guesswork. In %s the "
    "take-home band on this page runs %s. The gap between hourly and salaried shows up in three "
    "places: overtime (hourly earns it, salaried usually does not), benefits (salaried more often "
    "carries a health plan and paid leave), and hours (hourly can be cut, salaried is fixed). Compare "
    "the figure you get above against a salary offer's take-home, not against its gross.</p>\n"
    % (n, band) +
    "<h2 class=\"reveal\">What $20 and $40 an hour actually leave you</h2>\n"
    + worked_example(slug, s) + "\n" +
    "<h2 class=\"reveal\">Common questions</h2>\n"
    "<div class=\"faq\">\n"
    + "".join("<h3>%s</h3>\n<p>%s</p>\n" % (q, a) for q, a in state_questions(slug, s)) +
    "<h3>Is the %s estimate exact?</h3>\n"
    "<p>The federal layer uses 2026 IRS figures and current FICA rates. The state layer follows %s's "
    "published schedule. Credits, exemptions and local taxes are not included.</p>\n"
    "<h3>What if I work in another state?</h3>\n"
    "<p>Many states have reciprocity. Without it you can owe the work state and claim a credit at home. "
    "This page assumes one state.</p>\n"
    "<h3>Where is the full %s paycheck calculator?</h3>\n"
    "<p>The <a href=\"/paycheck-calculator-%s/\">full %s paycheck calculator</a> runs salary amounts "
    "instead of hourly rates and adds filing status, so use it when you have an offer in hand. This "
    "page is for hourly pay; the two use the same federal and state layers.</p>\n"
    "</div>\n"
    "<p class=\"muted\">%s hourly take-home figures above are annualised as rate x hours x 52 weeks.</p>\n"
    "</main>" % (n, n, slug, n, n)
)
