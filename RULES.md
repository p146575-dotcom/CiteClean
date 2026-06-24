# CiteClean 0.1 rule reference

Rules are stable identifiers. Severity describes the urgency of review, not certainty.

| ID | Severity | Check | Automatic fix |
|---|---|---|---|
| CC001 | Error | Missing title | No |
| CC002 | Warning | Unusually short title | No |
| CC003 | Warning | Missing author | No |
| CC004 | Warning | Possible multiple authors collapsed into one field | No |
| CC005 | Warning | Missing year | No |
| CC006 | Warning | Implausible or non-four-digit year | No |
| CC007 | Warning | Missing journal title for a journal article | No |
| CC008 | Info | Missing volume for a journal article | No |
| CC009 | Info | Missing pages or article number for a journal article | No |
| CC010 | Error | Invalid DOI syntax | No |
| CC011 | Info | Valid DOI stored in noncanonical form | Yes |
| CC012 | Warning | DOI in URL conflicts with DOI field | No |
| CC013 | Info | Repeated or surrounding whitespace | Yes |
| CC014 | Warning | Duplicate canonical DOI | Conditional removal |
| CC015 | Warning | Similar normalized title above threshold | Never |

`CC014` permits automatic removal only when the DOI values match and title similarity is at
least 0.98. The later record is proposed for removal and appears explicitly in the preview.

