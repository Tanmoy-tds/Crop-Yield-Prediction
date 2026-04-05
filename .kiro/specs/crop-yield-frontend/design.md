# Design Document: Crop Yield Prediction System Frontend

## Overview

The Crop Yield Prediction System frontend is a React-based single-page application (SPA) that provides an intuitive interface for agricultural yield predictions. The application follows a component-based architecture with clear separation between presentation, business logic, and API communication layers.

The system consists of two main user flows:
1. **Prediction Flow**: Users input agricultural parameters → data is validated → API request is sent → results are displayed
2. **Analytics Flow**: Users navigate to dashboard → visualizations are rendered with sample/historical data

The application is built with modern React patterns including functional components, hooks for state management, and React Router for navigation. Tailwind CSS provides utility-first styling for rapid UI development and consistent design.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    React Application                     │
│  ┌────────────────────────────────────────────────────┐ │
│  │              App Component (Router)                 │ │
│  │  ┌──────────────────┐    ┌──────────────────────┐ │ │
│  │  │   Home Page      │    │   Dashboard Page     │ │ │
│  │  │  ┌────────────┐  │    │  ┌────────────────┐ │ │ │
│  │  │  │Prediction  │  │    │  │  Chart         │ │ │ │
│  │  │  │Form        │  │    │  │  Components    │ │ │ │
│  │  │  └────────────┘  │    │  └────────────────┘ │ │ │
│  │  │  ┌────────────┐  │    │                      │ │ │
│  │  │  │Result Card │  │    │                      │ │ │
│  │  │  └────────────┘  │    │                      │ │ │
│  │  └──────────────────┘    └──────────────────────┘ │ │
│  └────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────┐ │
│  │              Shared Components                      │ │
│  │    Navbar | LoadingSpinner | ErrorMessage          │ │
│  └────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────┐ │
│  │                  API Client Layer                   │ │
│  │              (Axios HTTP Client)                    │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
                ┌───────────────────────┐
                │   FastAPI Backend     │
                │   (External System)   │
                └───────────────────────┘
```

### Component Hierarchy

```
App
├── Navbar
└── Routes
    ├── Home
    │   ├── PredictionForm
    │   │   ├── FormInput (State dropdown)
    │   │   ├── FormInput (District text)
    │   │   ├── FormInput (Season dropdown)
    │   │   ├── FormInput (Crop dropdown)
    │   │   ├── FormInput (Year number)
    │   │   ├── FormInput (Area number)
    │   │   └── SubmitButton
    │   ├── LoadingSpinner (conditional)
    │   └── ResultCard (conditional)
    └── Dashboard
        ├── CropDistributionChart
        ├── YieldTrendsChart
        └── AreaProductionScatter
```

### Data Flow

1. **User Input → Validation → API Call → Result Display**
   - User fills form → onChange handlers update component state
   - Submit triggers validation → if valid, API call initiated
   - Loading state activated → API response received
   - Result state updated → ResultCard renders with data

2. **State Management Strategy**
   - Local component state (useState) for form inputs and UI state
   - No global state management needed (application is simple enough)
   - API responses stored in component state
   - Chart data can be hardcoded or fetched from API (future enhancement)

## Components and Interfaces

### 1. API Client Module (`api/api.js`)

**Purpose**: Centralized HTTP communication with backend API

**Interface**:
```javascript
// Configuration
const API_BASE_URL = 'http://127.0.0.1:8000';

// Function: submitPrediction
// Input: predictionData object with fields:
//   - State_Name: string
//   - District_Name: string
//   - Season: string
//   - Crop: string
//   - Crop_Year: number
//   - Area: number
// Output: Promise<{ predicted_yield: number }>
// Throws: Error with message on failure
async function submitPrediction(predictionData)
```

**Implementation Notes**:
- Uses Axios for HTTP requests
- POST request to `/predict` endpoint
- Content-Type: application/json
- Error handling wraps network and HTTP errors
- Returns parsed JSON response

### 2. Navbar Component (`components/Navbar.js`)

**Purpose**: Application navigation header

**Props**: None

**State**: None (uses React Router's NavLink for active state)

**Rendering**:
- Fixed top navigation bar
- Logo/title on left
- Navigation links (Home, Dashboard) on right
- Active link highlighted with different color
- Responsive: hamburger menu on mobile (optional enhancement)

**Styling**:
- Background: primary green (#2E7D32)
- Text: white
- Height: 64px
- Shadow for depth

### 3. PredictionForm Component (`components/PredictionForm.js`)

**Purpose**: Collect agricultural input data from users

**Props**:
```javascript
{
  onPredictionSuccess: (result) => void,  // Callback with prediction result
  onPredictionError: (error) => void      // Callback with error
}
```

**State**:
```javascript
{
  formData: {
    State_Name: string,
    District_Name: string,
    Season: string,
    Crop: string,
    Crop_Year: number,
    Area: number
  },
  errors: {
    [fieldName]: string  // Validation error messages
  },
  isSubmitting: boolean
}
```

**Validation Rules**:
- All fields required
- Crop_Year: must be number, range 1997-2025
- Area: must be positive number
- State_Name, Season, Crop: must be from dropdown options

**Dropdown Options**:
- States: ["Andhra Pradesh", "Karnataka", "Maharashtra", "Punjab", "Tamil Nadu", "Uttar Pradesh", "West Bengal", ...]
- Seasons: ["Kharif", "Rabi", "Whole Year", "Summer", "Winter", "Autumn"]
- Crops: ["Rice", "Wheat", "Cotton", "Sugarcane", "Maize", "Jowar", "Bajra", ...]

**Event Handlers**:
- `handleInputChange(field, value)`: Updates formData state
- `handleSubmit(event)`: Validates, calls API, invokes callbacks

### 4. ResultCard Component (`components/ResultCard.js`)

**Purpose**: Display prediction results

**Props**:
```javascript
{
  result: {
    predicted_yield: number,
    inputData: object  // Echo of input parameters
  }
}
```

**Rendering**:
- Card layout with rounded corners
- Large display of predicted yield (e.g., "3.72 tons/hectare")
- Summary of input parameters used
- Success color scheme (light green background)
- Icon or illustration (optional)

### 5. LoadingSpinner Component (`components/LoadingSpinner.js`)

**Purpose**: Visual feedback during async operations

**Props**: None

**Rendering**:
- Centered spinner animation
- Semi-transparent overlay (optional)
- "Loading..." text
- CSS animation or SVG spinner

### 6. Charts Component (`components/Charts.js`)

**Purpose**: Render data visualizations using Chart.js

**Sub-components**:

**CropDistributionChart**:
- Type: Bar chart or Pie chart
- Data: Crop types and their frequencies
- X-axis: Crop names
- Y-axis: Count or percentage

**YieldTrendsChart**:
- Type: Line chart
- Data: Yield values over years
- X-axis: Years
- Y-axis: Yield (tons/hectare)

**AreaProductionScatter**:
- Type: Scatter plot
- Data: Area (x) vs Production (y) points
- Shows correlation between area and production

**Props**:
```javascript
{
  data: array,  // Chart-specific data structure
  title: string
}
```

**Implementation**:
- Uses react-chartjs-2 wrapper
- Responsive: maintainAspectRatio configuration
- Color scheme matches application theme
- Sample data hardcoded initially (can be replaced with API data)

### 7. Home Page (`pages/Home.js`)

**Purpose**: Main prediction interface

**State**:
```javascript
{
  predictionResult: object | null,
  error: string | null,
  isLoading: boolean
}
```

**Layout**:
- Container with max-width for readability
- PredictionForm at top
- LoadingSpinner shown when isLoading=true
- ResultCard shown when predictionResult exists
- Error message shown when error exists

### 8. Dashboard Page (`pages/Dashboard.js`)

**Purpose**: Analytics and insights page

**State**:
```javascript
{
  chartData: {
    cropDistribution: array,
    yieldTrends: array,
    areaProduction: array
  }
}
```

**Layout**:
- Grid layout for charts (responsive: 1 column mobile, 2-3 columns desktop)
- Each chart in a card container
- Title for each visualization
- Optional filters or controls (future enhancement)

## Data Models

### PredictionRequest

```javascript
{
  State_Name: string,      // e.g., "Punjab"
  District_Name: string,   // e.g., "Amritsar"
  Season: string,          // e.g., "Kharif"
  Crop: string,            // e.g., "Rice"
  Crop_Year: number,       // e.g., 2023
  Area: number             // e.g., 1500 (hectares)
}
```

### PredictionResponse

```javascript
{
  predicted_yield: number  // e.g., 3.72 (tons per hectare)
}
```

### FormValidationError

```javascript
{
  field: string,           // Field name with error
  message: string          // Error message to display
}
```

### ChartDataPoint

```javascript
// For Crop Distribution
{
  crop: string,
  count: number
}

// For Yield Trends
{
  year: number,
  yield: number
}

// For Area vs Production
{
  area: number,
  production: number
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Form dropdown completeness
*For any* rendering of the PredictionForm component, all dropdown fields (State_Name, Season, Crop) should contain their complete set of required options as specified in the design.
**Validates: Requirements 1.2, 1.3, 1.4**

### Property 2: Numeric input validation
*For any* input to numeric fields (Crop_Year, Area), the validation system should reject non-numeric values and negative values for Area, displaying appropriate error messages.
**Validates: Requirements 1.5, 1.6, 2.2, 2.3**

### Property 3: Required field validation
*For any* form submission attempt with one or more empty required fields, the validation system should prevent submission and display error messages for all empty fields.
**Validates: Requirements 2.1**

### Property 4: Year range validation
*For any* Crop_Year value outside the range 1997-2025, the validation system should display a warning message while still allowing submission.
**Validates: Requirements 2.4**

### Property 5: Valid input enables submission
*For any* complete set of valid form inputs (all fields filled with valid values), the submit button should be enabled and submission should be allowed.
**Validates: Requirements 2.5**

### Property 6: API request structure
*For any* valid form submission, the API client should send a POST request to the correct endpoint with all form fields included in the JSON payload.
**Validates: Requirements 3.1, 3.2**

### Property 7: API response parsing
*For any* successful API response containing a predicted_yield field, the API client should correctly parse and return the numeric yield value.
**Validates: Requirements 3.3**

### Property 8: Error handling completeness
*For any* API error (HTTP error or network failure), the API client should capture the error, provide error details, and notify the user through the UI.
**Validates: Requirements 3.4, 3.5, 5.4**

### Property 9: Result display formatting
*For any* prediction result received, the ResultCard component should display the yield value formatted to exactly two decimal places along with all input parameters used.
**Validates: Requirements 4.1, 4.2, 4.4**

### Property 10: Result state transitions
*For any* new prediction request, the previous result should be cleared before the new result is displayed, ensuring no stale data is shown.
**Validates: Requirements 4.3**

### Property 11: Loading state management
*For any* API request lifecycle (start → in-progress → complete), the loading indicator should be visible during the in-progress phase, the submit button should be disabled during in-progress, and results should be shown only after completion.
**Validates: Requirements 5.1, 5.2, 5.3**

### Property 12: Error recovery UI
*For any* error state, the application should display an error message with details and provide a clear retry mechanism (enabled submit button or retry button).
**Validates: Requirements 5.5**

### Property 13: Navigation functionality
*For any* click on navigation links (Home or Dashboard), the application should navigate to the correct route and update the URL accordingly.
**Validates: Requirements 6.2, 6.3**

### Property 14: Navigation state persistence
*For any* navigation between pages, form data and application state should be preserved appropriately (form state cleared on navigation, but app-level state maintained).
**Validates: Requirements 6.4**

### Property 15: Active route highlighting
*For any* current route, the corresponding navigation link should have active styling to indicate the current page.
**Validates: Requirements 6.5**

### Property 16: Chart responsiveness
*For any* viewport size change, all chart components should adapt their dimensions and maintain readability, with appropriate scaling for mobile and desktop viewports.
**Validates: Requirements 7.5, 8.5**

### Property 17: Responsive layout adaptation
*For any* viewport width, the application should display multi-column layout for desktop sizes (≥768px) and single-column stacked layout for mobile sizes (<768px), with components adapting sizes and spacing accordingly.
**Validates: Requirements 8.1, 8.2, 8.3**

### Property 18: Mobile form optimization
*For any* mobile viewport (<768px), form inputs should be full-width with touch targets of at least 44x44 pixels for accessibility.
**Validates: Requirements 8.4**

### Property 19: Color palette consistency
*For any* rendered component, colors used should come from the specified palette (primary green #2E7D32, light green #A5D6A7, white, dark gray), with no arbitrary colors introduced.
**Validates: Requirements 9.1**

### Property 20: Interactive element styling
*For any* interactive element (button, link, input), hover states should be defined with smooth transitions, and cards/buttons should have rounded corners (border-radius ≥ 4px).
**Validates: Requirements 9.2, 9.3**

### Property 21: Text accessibility
*For any* text element, font size should be at least 14px for body text and 16px for inputs, with color contrast ratios meeting WCAG AA standards (4.5:1 for normal text).
**Validates: Requirements 9.5**

## Error Handling

### Client-Side Validation Errors

**Strategy**: Validate inputs before API submission to provide immediate feedback

**Error Types**:
1. **Empty Field Errors**: Display "This field is required" below empty required fields
2. **Type Errors**: Display "Please enter a valid number" for non-numeric inputs
3. **Range Errors**: Display "Year should be between 1997 and 2025" for out-of-range years
4. **Negative Value Errors**: Display "Area must be a positive number" for negative Area values

**Implementation**:
- Validation triggered on form submission
- Individual field errors stored in component state
- Error messages displayed below respective input fields
- Form submission prevented until all errors resolved

### API Communication Errors

**Strategy**: Graceful degradation with clear user feedback

**Error Types**:
1. **Network Errors**: Connection failures, timeouts
   - Message: "Unable to connect to the prediction service. Please check your connection and try again."
   - Action: Enable retry button

2. **HTTP 4xx Errors**: Client errors (bad request, validation failures)
   - Message: "Invalid input data: [error details from API]"
   - Action: Display specific field errors if provided by API

3. **HTTP 5xx Errors**: Server errors
   - Message: "The prediction service is temporarily unavailable. Please try again later."
   - Action: Enable retry button

4. **Timeout Errors**: Request takes too long
   - Message: "Request timed out. Please try again."
   - Action: Enable retry button

**Implementation**:
- Try-catch blocks around all API calls
- Axios interceptors for global error handling
- Error state stored in component state
- Error messages displayed in prominent alert/banner
- Automatic error clearing on new submission

### Chart Rendering Errors

**Strategy**: Fail gracefully with fallback UI

**Error Types**:
1. **Missing Data**: No data available for charts
   - Fallback: Display "No data available" message with sample data option

2. **Chart.js Errors**: Library initialization or rendering failures
   - Fallback: Display error message and skip chart rendering

**Implementation**:
- Error boundaries around chart components
- Conditional rendering based on data availability
- Console logging for debugging

### Routing Errors

**Strategy**: Redirect to safe default

**Error Types**:
1. **Invalid Routes**: User navigates to non-existent path
   - Action: Redirect to Home page (/)
   - Display: Brief notification "Page not found, redirected to home"

**Implementation**:
- Catch-all route in React Router
- Redirect component for invalid paths

## Testing Strategy

### Overview

The testing strategy employs a dual approach combining unit tests for specific scenarios and property-based tests for universal correctness properties. This ensures both concrete bug detection and comprehensive input coverage.

### Unit Testing

**Framework**: Jest + React Testing Library

**Focus Areas**:
1. **Component Rendering**: Verify components render without crashing
2. **User Interactions**: Test button clicks, form submissions, input changes
3. **Edge Cases**: Empty states, error states, loading states
4. **Integration Points**: API client integration, routing integration

**Example Unit Tests**:
- PredictionForm renders all input fields
- Clicking submit with empty form shows validation errors
- Successful API response displays ResultCard
- Navigation links route to correct pages
- Error message displays when API fails
- Loading spinner shows during API call

**Configuration**:
- Tests located in `__tests__` directories or `.test.js` files
- Mock API calls using Jest mocks
- Mock Chart.js to avoid canvas rendering issues in tests
- Use React Testing Library queries for accessibility-focused testing

### Property-Based Testing

**Framework**: fast-check (JavaScript property-based testing library)

**Focus Areas**:
1. **Input Validation**: Test validation logic across all possible inputs
2. **API Integration**: Test request/response handling with generated data
3. **State Transitions**: Test component state changes with random sequences
4. **Responsive Behavior**: Test layout adaptation with random viewport sizes

**Property Test Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with comment: `// Feature: crop-yield-frontend, Property N: [property text]`
- Custom generators for domain-specific data (states, crops, seasons)

**Example Property Tests**:

```javascript
// Feature: crop-yield-frontend, Property 2: Numeric input validation
test('Property 2: Numeric input validation', () => {
  fc.assert(
    fc.property(
      fc.oneof(fc.string(), fc.constant('abc'), fc.constant('12.34.56')),
      (invalidInput) => {
        const result = validateNumericInput(invalidInput);
        expect(result.isValid).toBe(false);
        expect(result.error).toBeDefined();
      }
    ),
    { numRuns: 100 }
  );
});

// Feature: crop-yield-frontend, Property 6: API request structure
test('Property 6: API request structure', () => {
  fc.assert(
    fc.property(
      fc.record({
        State_Name: fc.constantFrom('Punjab', 'Karnataka', 'Maharashtra'),
        District_Name: fc.string({ minLength: 1 }),
        Season: fc.constantFrom('Kharif', 'Rabi', 'Summer'),
        Crop: fc.constantFrom('Rice', 'Wheat', 'Cotton'),
        Crop_Year: fc.integer({ min: 1997, max: 2025 }),
        Area: fc.float({ min: 0.1, max: 10000 })
      }),
      async (formData) => {
        const mockAxios = jest.spyOn(axios, 'post');
        await submitPrediction(formData);
        
        expect(mockAxios).toHaveBeenCalledWith(
          'http://127.0.0.1:8000/predict',
          expect.objectContaining(formData),
          expect.any(Object)
        );
      }
    ),
    { numRuns: 100 }
  );
});

// Feature: crop-yield-frontend, Property 17: Responsive layout adaptation
test('Property 17: Responsive layout adaptation', () => {
  fc.assert(
    fc.property(
      fc.integer({ min: 320, max: 1920 }),
      (viewportWidth) => {
        const { container } = render(<Home />);
        window.innerWidth = viewportWidth;
        window.dispatchEvent(new Event('resize'));
        
        const layout = container.querySelector('.layout');
        if (viewportWidth >= 768) {
          expect(layout).toHaveClass('multi-column');
        } else {
          expect(layout).toHaveClass('single-column');
        }
      }
    ),
    { numRuns: 100 }
  );
});
```

### Test Coverage Goals

- **Line Coverage**: Minimum 80%
- **Branch Coverage**: Minimum 75%
- **Function Coverage**: Minimum 85%
- **Critical Paths**: 100% (form submission, API calls, error handling)

### Testing Workflow

1. **Development**: Write unit tests alongside component development
2. **Property Tests**: Write property tests after core functionality is complete
3. **Continuous Integration**: Run all tests on every commit
4. **Pre-deployment**: Full test suite must pass before deployment

### Manual Testing Checklist

While automated tests cover most functionality, manual testing should verify:
- Visual appearance matches design specifications
- Animations and transitions are smooth
- Accessibility with keyboard navigation
- Cross-browser compatibility (Chrome, Firefox, Safari, Edge)
- Mobile device testing on real devices
- Performance with slow network conditions

## Implementation Notes

### Technology Stack Summary

- **React**: 18.x (latest stable)
- **React Router**: 6.x for routing
- **Axios**: 1.x for HTTP requests
- **Tailwind CSS**: 3.x for styling
- **Chart.js**: 4.x with react-chartjs-2 wrapper
- **fast-check**: Latest version for property-based testing
- **Jest**: 29.x (included with Create React App)
- **React Testing Library**: Latest version

### Development Setup

1. Create React App initialization
2. Install dependencies: `npm install axios react-router-dom chart.js react-chartjs-2 fast-check`
3. Configure Tailwind CSS (tailwind.config.js, postcss.config.js)
4. Set up directory structure (api/, components/, pages/)
5. Configure proxy for API calls in package.json (optional)

### Build and Deployment

- **Development**: `npm start` (runs on localhost:3000)
- **Production Build**: `npm run build` (creates optimized build in /build)
- **Deployment**: Static hosting (Netlify, Vercel, AWS S3 + CloudFront)
- **Environment Variables**: Use .env files for API base URL configuration

### Future Enhancements

- User authentication and session management
- Historical predictions storage and retrieval
- Advanced filtering and search on Dashboard
- Export predictions to CSV/PDF
- Real-time data updates via WebSocket
- Offline support with service workers
- Multi-language support (i18n)
- Dark mode theme toggle
