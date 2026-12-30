// CI uses the runner's installed Chrome and an isolated test dependency.
module.exports = () => require('playwright-core').chromium.launch({channel:'chrome'});
