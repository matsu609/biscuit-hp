import {model} from './node_modules/budoux/dist/data/models/ja.js';
import {HTMLProcessingParser} from './node_modules/budoux/dist/html_processor.js';
// Phrase-aware Japanese line breaks: inserts <wbr> between phrases so mobile
// screens do not wrap in the middle of a word. Text content is unchanged.
const parser = new HTMLProcessingParser(model, {separator: document.createElement('wbr')});
parser.applyToElement(document.body);
