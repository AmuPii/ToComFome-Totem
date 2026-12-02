import { BrowserRouter, Route, Routes } from 'react-router-dom';

export default function AppRoutes() {
  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="*"
          element={
            <main className="flex min-h-screen items-center justify-center bg-orange-50 px-6 text-center">
              <h1 className="text-3xl font-bold text-orange-700">
                ToComFome Totem
              </h1>
            </main>
          }
        />
      </Routes>
    </BrowserRouter>
  );
}
