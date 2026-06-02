document.addEventListener('DOMContentLoaded', () => {
    const slides = document.querySelectorAll('.slide')
    const prev = document.querySelector('.prev')
    const next = document.querySelector('.next')
    let currIndex = 0
    let slideInterval
    let intervalTime = 3000

    slides.forEach((slide, index) =>{
        if (slide.classList.contains('active')){
            currIndex = index
        }
    })

    function changeSlider(index){
        slides[currIndex].classList.remove('active')
        if (index >= slides.length){
            currIndex = 0
        }
        else if(index < 0){
            currIndex = slides.length - 1
        }
        else{
            currIndex = index
        }
        slides[currIndex].classList.add('active')
    }

    function startAutoPlay(){
        slideInterval = setInterval(() => {
            changeSlider(currIndex + 1)
        }, intervalTime)
    }

    prev.addEventListener('click', () => {
        changeSlider(currIndex - 1)
    })

    next.addEventListener('click', () => {
        changeSlider(currIndex + 1)
    })

    console.log(next)

    startAutoPlay()
})