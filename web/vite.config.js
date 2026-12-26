import {defineConfig} from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [
    react(),
    {
      name: 'essence-share-image',
      transformIndexHtml(html) {
        const domain = process.env.VERCEL_PROJECT_PRODUCTION_URL
        return domain ? html.replace('/thumbnail.jpg', 'https://' + domain + '/thumbnail.jpg') : html
      },
    },
  ],
  build: {
    license: {fileName: 'licenses/dependencies.txt'},
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            {name: 'three-core', test: /three\.core\.js$/},
            {name: 'three-renderer', test: /three\.module\.js$/},
          ],
        },
      },
    },
  },
})
