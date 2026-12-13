export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: { display: ["Fraunces", "Georgia", "serif"], sans: ["Instrument Sans", "system-ui", "sans-serif"] },
      colors: { ink: "#1b1f3b", paper: "#f6f4ef", stub: "#e4572e", teal: "#0f766e", mist: "#e9e6dd" },
    },
  },
  plugins: [],
};
