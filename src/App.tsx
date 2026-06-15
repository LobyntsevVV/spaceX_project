import {
  BrowserRouter,
  Routes,
  Route
} from "react-router-dom";
import Navigation from "./components/Navigation";
import CustomBreadcrumbs from "./components/CustomBreadcrumbs";
import ServicesPage from "./pages/ServicesPage";
import ServiceDetailsPage from "./pages/ServiceDetailsPage";
import RequestPage from "./pages/RequestPage";
function App() {
  return (
    <BrowserRouter>
      <Navigation />
      <CustomBreadcrumbs />
      <Routes>
        <Route
          path="/"
          element={<ServicesPage />}
        />
        <Route
          path="/services/:id"
          element={<ServiceDetailsPage />}
        />
        <Route
          path="/request"
          element={<RequestPage />}
        />
      </Routes>
    </BrowserRouter>
  );
}
export default App;