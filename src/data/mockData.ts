import type { Service } from "../types/Service";
export const services: Service[] = [
    {
        id: 1,
        title: "Жилой модуль",
        image: "/images/module.PNG",
        weight: 1000,
        volume: 250
    },
    {
        id: 2,
        title: "Провизия",
        image: "/images/provision.PNG",
        weight: 1,
        volume: 15
    },
    {
        id: 3,
        title: "Техника",
        image: "/images/tech.PNG",
        weight: 100,
        volume: 50
    },
    {
        id: 4,
        title: "Прекурсоры",
        image: "/images/precurs.PNG",
        weight: 15,
        volume: 7
    },
    {
        id: 5,
        title: "Инструменты",
        image: "",
        weight: 10,
        volume: 5
    }
];
export const requestData = {
    date: "2026-03-01",
    description: "до северной станции",
    count: 2
};