// L-Mobile Chatbot Extension - Background Script

chrome.runtime.onInstalled.addListener(() => {
    console.log('L-Mobile Chatbot Extension installed');
});

// Handle extension icon click
chrome.action.onClicked.addListener((tab) => {
    console.log('Extension icon clicked');
});

// Listen for messages from content script or popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.type === 'getStatus') {
        // Check if server is running
        fetch('http://localhost:8000/status')
            .then(response => response.json())
            .then(data => {
                sendResponse({ success: true, status: data });
            })
            .catch(error => {
                sendResponse({ success: false, error: error.message });
            });
        return true; // Keep message channel open for async response
    }
});

// Handle installation
chrome.runtime.onInstalled.addListener((details) => {
    if (details.reason === 'install') {
        console.log('L-Mobile Chatbot Extension installed for the first time');
    } else if (details.reason === 'update') {
        console.log('L-Mobile Chatbot Extension updated');
    }
}); 